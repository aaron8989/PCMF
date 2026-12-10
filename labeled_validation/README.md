# Labeled Windows benchmark (revision 5)

This supplement adds two exploratory supervised profile experiments and a third dataset's attribution audit to the prior external benchmark package. It does not establish independently verified malicious/benign event ground truth or operational detection accuracy. The acceptance gate is evaluated with published labels; no candidate met both held-out targets. No raw data, executable attack tools, or raw event contents are redistributed.

## Reproduction on Windows

Use the exact three uploaded archives identified in `input_manifest.csv`. Extract the evaluated CSV from `LMD-2023-20261210T041909Z-1-001.zip` by opening its inner `full-csv(Evaluated Titles).rar` with a trusted archive utility; extract only `full-csv(Evaluated Titles).csv`. The other LMD archives are not inputs. The script reads the SILRAD and Windows-APT archives directly as data; do not run code from them. Verify file hashes (PowerShell `Get-FileHash -Algorithm SHA256`).

From the extracted research package's `labeled_validation` folder:

```powershell
py -m pip install -r requirements.txt
$Data = 'C:\Research\PCMF_Datasets'
py .\labeled_benchmark.py "$Data\SILRAD-dataset-SILRAD-1.0.zip" "$Data\full-csv(Evaluated Titles).csv" "$Data\Windows-APT 2025 A Dataset for APT-Inspired Attack.zip"
```

The script writes `audit.json`, `profiles.csv`, `labeled_results.csv`, `versions.json` in its own folder. `labeled_results.csv` includes all ten profile combinations and calibration/holdout confusion matrices, recall, FPR, precision, F1, average precision and ROC AUC. The script's selection criterion uses calibration results only. The holdout is not used to tune parameters or substitute a different profile. A fixed histogram gradient boosting classifier and threshold are used; no claim of optimal detector performance is made. The protocol is exploratory, not preregistered. Field count is a candidate-ranking proxy, not a privacy metric. See manuscript section 7.9 for the full design and limitations.

## Dataset provenance

- SILRAD-1.0, Zenodo DOI 10.5281/zenodo.17104902. Uploaded ZIP MD5 matches the published listing. The supplied training and test CSVs contain precomputed numerical feature representations; provenance of their encoding cannot be independently established. Remove 505 held-out rows whose full predictor hashes occur in training; split training by full-predictor-hash group. No session identifiers are supplied for confirming independent runs.
- LMD Dataset Collections, https://github.com/ChristosSmiliotopoulos/Lateral-Movement-Dataset--LMD_Collections; accompanying paper DOI 10.1007/s10207-023-00725-8. The supplied evaluated table has 1,777,930 rows rather than the published 1,752,890 raw events; it is a processed derivative with rule-based labels, not verified canonical raw data. Use date indicators only to define time partitions. Class 1 is absent from later partitions. Other variants may overlap and were not pooled. File digest identifies the exact evaluated table.
- Windows-APT 2025 v4, Mendeley DOI 10.17632/b8fmtzvpy8.4; accompanying paper DOI 10.1016/j.dib.2026.112569. Attribution tiers are derived from scenario context and technique tags. No binary classifier evaluation on this corpus because untagged is not a verified benign label. Audit uses all 16 partitions of the supplied mapping table and no raw logs.

Previous package files and their results remain unchanged; this directory supersedes earlier suggestions that no Windows labeled benchmarks were available. The full prior review limitations and publication disclosure remain applicable. Obtain independent, target-representative event or run labels before stronger deployment claims; complete systematic database screening, confirm correspondence/funding statements, and independently reproduce results prior to submission.
