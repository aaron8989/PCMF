# Literature review record and prospective protocol
Date: 9 December 2026. Search status: targeted search, not exhaustive systematic review.

## Actual search approach
Public web search accessed publisher and institutional pages, including Oxford Academic, ACM, USENIX, ScienceDirect, SAGE, NIST, MITRE, CMU SEI, UNSW and UNB. Searches were ranked by the search engine; full database exports were not available. Candidate source records are in review_sources.csv. Some publisher pages supplied abstracts rather than full text. No count of all hits or excluded records is claimed. This is a single-reviewer working search and no formal risk-of-bias or independent double screening has been completed.

Actual query strings (selected from searches executed):
- optimal audit logging security provenance selective logging attack detection privacy log minimization optimization research
- privacy aware intrusion detection log minimization risk based access control optimal monitoring telemetry proportionality research
- privacy aware security logging optimal audit logging provenance adaptive logging tactical research privacy minimization
- optimal logging security audit log selection attack coverage optimization log selection forensic logging
- privacy risk quantitative data minimization optimization surveillance data retention cybersecurity monitoring
- privacy due diligence model employee monitoring workplace surveillance privacy data protection model journal
- privacy aware integrated log system threat detection log privacy 2025
- privacy preserving audit log selective logging ProTracer LogGC BEEP security USENIX
- privacy risk assessment LINDDUN threat modeling privacy engineering data minimization formal optimization
- robust optimization price of robustness Bertsimas Sim 2004
- workplace surveillance privacy monitoring cybersecurity employee privacy systematic review Kayas privacy due diligence authors
- security audit logging optimization selective logging ProTracer BEEP LogGC tactical provenance logging attack detection USENIX

## Prospective database protocol (not executed)
Search Scopus, Web of Science Core Collection, IEEE Xplore, ACM Digital Library and OpenAlex; supplementary Google Scholar citation chasing. In each interface record the exact translated search string, database edition, search date, time, limits, retrieved count, and export file. Search title, abstract, and keywords, with no initial date restriction; English full texts for primary screening, noting language bias. Example concept strings (adapt syntax, do not claim these have been run):
A: ("security monitoring" OR "intrusion detection" OR "audit log*" OR "security telemetry" OR "digital forensic*") AND (privac* OR proportional* OR "data minimization" OR "data minimisation" OR surveillance)
B: ("audit log*" OR telemetry OR provenance OR "forensic readiness") AND (optim* OR "selective logging" OR adapt* OR retention OR "evidence coverage")
C: ("workplace surveillance" OR "employee monitoring" OR "worker monitoring") AND (framework OR governance OR proportional* OR risk)
D: ("privacy-aware" OR "privacy-preserving") AND ("threat detection" OR logging OR monitoring OR "access control") AND (risk OR optim* OR policy OR adapt*)

Export DOI, title, authors, year, abstract, index and URL. Deduplicate DOI, then normalized title/year; preserve raw exports and a duplicate log. Include research proposing/evaluating monitoring selection, privacy-risk governance, evidence preservation, temporal access, or logging optimization; include primary standards separately as normative evidence. Exclude unrelated physical-only surveillance, generic security tools without relevant logging or privacy contribution, editorials with no relevant analytical content, and duplicate reports (link related versions). Do not exclude a paper for competing with PCMF. Record full-text exclusion reason per candidate. Screen all records, backward/forward trace closest papers and record date and counts. Extract unit of decision, data sources, objective, hard constraints, privacy construct, coverage metric, uncertainty treatment, retention/expiry, infeasibility behavior, benchmark, data/code availability and limitations. Assess quality by transparent inputs, evaluation independence, construct validity and reproducibility, rather than a single arbitrary score. Keep an auditable screening ledger; report PRISMA-style flow only from actual counts. Ideally have a second reviewer independently audit a sample or disclose the single-reviewer limitation. If a directly equivalent method is identified, revise the novelty claim before submission. Reference: Page et al., BMJ 2021;372:n71, doi:10.1136/bmj.n71.

## 9 December 2026 follow-up search
Actual additional queries (selected, verbatim or normalized whitespace):
- security audit logging optimization selective logging provenance attack investigation log reduction BEEP ProTracer LogGC tactical provenance
- privacy aware intrusion detection data minimization security log selection optimization employee monitoring privacy proportionality logging
- cybersecurity monitoring privacy optimization log selection minimum attack detection feature selection NSL KDD dataset feature group
- public cybersecurity benchmark small csv intrusion detection dataset raw github NSL KDD KDDTest+ download
- Wolsey 1982 analysis greedy algorithm submodular set covering problem cost effectiveness
- Bertsimas Sim price of robustness 2004 budget uncertainty robust optimization paper
- MITRE ATT&CK detection strategies analytics log sources security monitoring data components detection rules benchmark
- security telemetry collection optimization detection coverage log source selection MITRE ATT&CK set cover research
- privacy preserving audit logging security monitoring privacy employee workplace proportionality systematic review
- security monitoring privacy proportionality optimal logging telemetry privacy risk framework quantitative employee monitoring privacy-aware access control audit logs Metoui
- data minimization cybersecurity logging privacy utility optimization privacy-aware integrated log system detection risk
- log privacy software logs systematic literature review sensitive attributes anonymization log datasets 2025
- audit log selection optimization security event logging minimum telemetry coverage threat detection sensor selection set cover academic
- privacy preserving cybersecurity monitoring privacy intrusion detection data minimization formal privacy optimization retention decision
- site:dl.acm.org "audit logging" "privacy" selection security telemetry data minimization
- site:ieeexplore.ieee.org telemetry selection intrusion detection privacy optimization logging
- "A logging maturity and decision model" Kern authors 103844
- "Towards Optimal Sensor Placement for Cybersecurity" Wagner 6022
- "Protecting Privacy in Software Logs" 3715779 authors
- "Minimum Telemetry Requirements" Center Threat Informed Defense
- "Selective encryption of sensitive fields in structured logs" 104550

Other searches verified titles/DOIs, selected ATT&CK analytic pages, and the published example repository. Twelve sources were added to the manuscript bibliography, with review depth noted in review_sources.csv. Prior entries represent the initial selected bibliography and were not all re-screened. The closest quantitative comparator was reconstructed from its public manuscript and repository. No complete search result count or exclusion count was available. Direct access to OpenAlex and Crossref API endpoints failed, as did original dataset file downloads; no full Scopus or Web of Science export was obtained. This remains a targeted review, not an exhaustive systematic database review. The prospective protocol above remains unexecuted.
