# PCMF external-record experiments (revision 4)

This directory supersedes the optional unexecuted network benchmark in the previous package. The earlier synthetic, requirements-based and published-method reconstruction results are unchanged. These are exploratory external-record tests of narrower subproblems, not confirmation of the complete PCMF model or a privacy-harm measurement.

## Reproduce locally on Windows

1. Extract the **research package** into a trusted working directory. Keep the 14 original input files together in a separate data directory. Do not execute anything inside the input archives. The scripts read archive members as data without extracting executables or packet contents to disk. Use the exact supplied files listed in `input_manifest.csv`; verify hashes before running. Raw datasets are not redistributed.
2. From PowerShell in the extracted `event_validation` directory, run:

```powershell
py -m pip install -r requirements.txt
$Data = 'C:\Research\PCMF_Datasets'
py .\network_benchmark.py "$Data\KDDTrain+.txt" "$Data\KDDTest+.txt"
py .\windows_benchmark.py "$Data"
py .\make_network_figure.py
```

The scripts write outputs beside themselves. Version pins are the tested environment versions; compatible versions may yield small differences. The Windows replay requires memory for the largest decompressed member. No network access is used by the scripts themselves. Package installation is separate.

## Data provenance and checks

- Saad. NSL-KDD Dataset, Zenodo version v1 (2025), https://doi.org/10.5281/zenodo.17424143. Both input MD5s match the public record (train `120b13c9092ab72d4902f2079143cc2c`, test `1e53a506c102628114ca1b1fa509b6a8`). The test file is a derived tab-delimited 42-column copy with Normal/Attack labels; the training file has 43 columns. Service value Attack4 appears in 306 attack-labeled test rows. Service is removed from both partitions and all comparators before fitting. No records removed. No label or difficulty used as predictor. This is **not** a verified canonical NSL-KDD test file.
- OTRF Security Datasets, https://github.com/OTRF/Security-Datasets, atomic Windows subcollections as supplied. Each input SHA-256 and archive-member SHA-256 is recorded. The screenshot indicated master; exact repository revision of downloaded files was not independently established. Verify publication/licensing permissions before sharing raw content. 161 relevant members, 153 unique by member hash, 111 unique host JSON files, 42 unique packet files. Eight duplicate members excluded. Packet files are inventoried, not dissected. No raw log content or packet payload exported.

## Fixed network selection protocol

Original pre-benchmark design (previous package): four groups, 15 profiles, 75:25 stratified training/validation split, seed 20261209, balanced logistic regression and validation thresholds 85% recall and 10% FPR. Integrity-driven adaptation: remove service from both splits before fitting; parse tab-separated derivative. The selection is made using validation only (minimum field count, then highest validation recall, then lexical tie-break); held-out metrics are computed afterward for all profiles for transparent comparison. No post-test retuning. The study was not preregistered. The eight-field profile fails the held-out recall target (64.43%), as do all 15 profiles. Full 40-field comparator also fails (62.39%). The 40 fields are all available eligible predictors, not all original fields. These are engineered network features, not a proxy for actual privacy harm or raw telemetry collection.

## Windows query-availability replay

Seven narrow questions and required fields are defined in the script from documented provider/event semantics, with event IDs 1, 3, 10, 11, 13 (Sysmon), 4624 (Security) and 4104 (PowerShell). Each question requires all of its fields to be present and non-null/nonempty/not a dash. A metadata-only, exact question projection, restricted projection (no CommandLine or ScriptBlockText), and full record policy are applied to the same JSON records. No per-record malicious/benign labels are assumed. Full and projected compact JSON are serialized by orjson, without line separators, to compare volume. Exact projection preserves fields by construction; this test measures field availability and volume, not independent detection efficacy. The two descriptive audit-clear and LSASS access counts in the capture CSV are event counts, not attack labels or accuracy measures, and are not used in selection. No raw field values are published. Questions were specified after acquiring the datasets; this is exploratory.

## Outputs

- `input_manifest.csv`, `software_versions.json`, `archive_inventory.csv`: exact input and member provenance; note that input hashes identify supplied bytes, not canonical source releases.
- `benchmark_manifest.json`, `benchmark_results.csv`, `network_run.txt`: chosen profile, all 15 outcomes and confusion counts.
- `windows_manifest.json`, `windows_capture_results.csv`, `windows_query_results.csv`, `windows_query_summary.csv`, `windows_run.txt`: all record and file-question counts plus serialization metrics.
- `figure6_network_benchmark.png`, `make_network_figure.py`: manuscript figure and reproduction code.

## Remaining work

Replicate on an authenticated canonical network partition and modern labeled multi-stream data; add independent Windows benign controls, labels or detection-rule ground truth, and timestamped retention/linkage tests. Conduct complete database screening with reproducible exports, deduplication and exclusion logs. The record benchmarks do not validate privacy costs, generalizability, or legal compliance. Verify all results and disclosure before submission.
