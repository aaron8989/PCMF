"""Offline, read-only query-availability replay on OTRF archives. No raw log values exported.
Usage: python windows_benchmark.py DATA_DIRECTORY (outputs alongside script)
All event files read from archive streams; packet captures inventoried, not dissected.
"""
import collections as C, csv, hashlib, io, json, sys, tarfile, zipfile
from pathlib import Path
import orjson
BASE=Path(sys.argv[1]);OUT=Path(__file__).resolve().parent
CATS=['credential_access','lateral_movement','persistence','defense_evasion','privilege_escalation','execution']
EXTRA=['empire_mimikatz_backupkeys_dcerpc_smb_lsarpc','empire_ninjacopy_dumping_ntds_dit_file_pcap','empire_shell_rubeus_asktgt_createnetonly','empire_shell_rubeus_asktgt_ptt','covenant_dcsync_dcerpc_drsuapi_DsGetNCChanges','empire_dcsync_dcerpc_drsuapi_DsGetNCChanges']
# Questions defined by the documented event semantics; not signatures or attack labels.
S='Microsoft-Windows-Sysmon'; W='Microsoft-Windows-Security-Auditing'; P='Microsoft-Windows-PowerShell'
RULES={(S,1):('process_creation',('Image','CommandLine')),(S,3):('network_connection',('Image','DestinationIp','DestinationPort')),(S,10):('process_access',('SourceImage','TargetImage','GrantedAccess')),(S,11):('file_creation',('Image','TargetFilename')),(S,13):('registry_value',('Image','TargetObject','Details')),(W,4624):('successful_logon',('TargetUserName','LogonType')),(P,4104):('script_block',('ScriptBlockText',))}
META=('SourceName','Channel','EventID','Hostname','TimeCreated','@timestamp')
# Restricted profile prohibits command line and raw script text. All alternatives maintain same metadata.
PROHIBITED={'CommandLine','ScriptBlockText'}
profiles=['full','metadata','question_projection','restricted_projection']
def compact(d):return len(orjson.dumps(d))
def present(d,k):return k in d and d[k] is not None and str(d[k]).strip() not in ('','-')
def rows_from(path):
 with zipfile.ZipFile(path) as z:
  for m in z.infolist():
   if m.is_dir() or '__MACOSX' in m.filename or Path(m.filename).name.startswith('._'):continue
   data=z.read(m)
   if m.filename.endswith('.zip'):
    with zipfile.ZipFile(io.BytesIO(data)) as inner:
     for x in inner.infolist():
      if not x.is_dir() and '__MACOSX' not in x.filename and not Path(x.filename).name.startswith('._'):yield m.filename+'!'+x.filename,inner.read(x)
   elif m.filename.endswith('.tar.gz'):
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as inner:
     for x in inner.getmembers():
      if x.isfile() and '__MACOSX' not in x.name and not Path(x.name).name.startswith('._'):yield m.filename+'!'+x.name,inner.extractfile(x).read()
   else:yield m.filename,data
def write(name,rows):
 if not rows:return
 with (OUT/name).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
seen={};inventory=[];capture=[];questions=[];byte_tot=C.Counter();all_events=0;all_bad=0;keytot=C.Counter()
for category in CATS+EXTRA:
 path=BASE/(category+'.zip');tactic=category if category in CATS else 'credential_access';
 for member,data in rows_from(path):
  digest=hashlib.sha256(data).hexdigest();ext=Path(member).suffix.lower();ident=f'{path.name}!{member}';kind='host_json' if ext=='.json' else 'packet_capture' if ext in ('.cap','.pcap','.pcapng') else 'other';duplicate=seen.get(digest,'');inventory.append(dict(tactic=tactic,archive=path.name,member=member,kind=kind,bytes=len(data),sha256=digest,duplicate_of=duplicate))
  if duplicate:continue
  seen[digest]=ident
  if kind!='host_json':continue
  n=bad=0;counts=C.Counter();bts=C.Counter();qc=C.Counter();fieldc=C.Counter();rawmatches=C.Counter()
  for line in io.BytesIO(data):
   if not line.strip():continue
   try:d=orjson.loads(line);assert isinstance(d,dict)
   except (ValueError,AssertionError,UnicodeDecodeError):bad+=1;continue
   n+=1;provider=d.get('SourceName');eid=d.get('EventID');
   try:eid=int(eid)
   except (ValueError,TypeError):eid=-1
   rule=RULES.get((provider,eid));meta={k:d[k] for k in META if k in d};required=rule[1] if rule else ()
   proj={k:d[k] for k in set(META)|set(required) if k in d};restricted={k:v for k,v in proj.items() if k not in PROHIBITED}
   variants={'full':d,'metadata':meta,'question_projection':proj,'restricted_projection':restricted}
   for name,v in variants.items():bts[name]+=compact(v);fieldc[name]+=len(v)
   if rule:
    question,fields=rule;qc[question]+=1
    for name,v in variants.items():
     if all(present(v,k) for k in fields):counts[(question,name)]+=1
   # Two descriptive evidence queries; counts, not attack detection rates.
   if provider=='Microsoft-Windows-Eventlog' and eid==1102:rawmatches['security_audit_clear']+=1
   if provider==S and eid==10 and str(d.get('TargetImage','')).lower().endswith('\\lsass.exe'):rawmatches['lsass_access']+=1
  all_events+=n;all_bad+=bad;byte_tot.update(bts);keytot.update(fieldc)
  capture.append(dict(tactic=tactic,capture=ident,sha256=digest,events=n,invalid_lines=bad,**{f'bytes_{k}':bts[k] for k in profiles},**{f'keys_{k}':fieldc[k] for k in profiles},audit_clear_matches=rawmatches['security_audit_clear'],lsass_access_matches=rawmatches['lsass_access']))
  for _,(q,fields) in RULES.items():
   questions.append(dict(tactic=tactic,capture=ident,question=q,required_fields=';'.join(fields),source_events=qc[q],**{f'answerable_{k}':counts[(q,k)] for k in profiles}))
 print(category,'done',flush=True)
write('archive_inventory.csv',inventory);write('windows_capture_results.csv',capture);write('windows_query_results.csv',questions)
summary=[]
for _,(q,fields) in RULES.items():
 subset=[x for x in questions if x['question']==q];summary.append(dict(question=q,required_fields=';'.join(fields),captures=len(subset),captures_with_source=sum(x['source_events']>0 for x in subset),source_events=sum(x['source_events'] for x in subset),**{f'answerable_{k}':sum(x[f'answerable_{k}'] for x in subset) for k in profiles},**{f'captures_answerable_{k}':sum(x[f'answerable_{k}']>0 for x in subset) for k in profiles}))
write('windows_query_summary.csv',summary)
info=dict(files=len(inventory),unique_files=len(seen),unique_host_captures=len(capture),unique_packets=sum(x['kind']=='packet_capture' and not x['duplicate_of'] for x in inventory),duplicates=sum(bool(x['duplicate_of']) for x in inventory),events=all_events,invalid_lines=all_bad,compact_json_bytes=dict(byte_tot),top_level_field_instances=dict(keytot),audit_clear_matches=sum(x['audit_clear_matches'] for x in capture),lsass_access_matches=sum(x['lsass_access_matches'] for x in capture),note='No event-level malicious/benign labels; no Windows TPR/FPR. Source-presence and field completeness only; packet files inventoried only. No raw values exported.')
(OUT/'windows_manifest.json').write_text(json.dumps(info,indent=2));print(info)
