# Proportional Cybersecurity Monitoring Framework (PCMF)

**Research reproducibility materials — 10 December 2026**

Associated manuscript: *Beyond detection: a proportional cybersecurity monitoring governance framework for regulated industries*, Aaron House, Independent Researcher. Manuscript status: prepared for submission; no publication or journal endorsement is asserted.

This repository contains the computational methods and archived results for the manuscript, including the synthetic optimization study, adapted and reconstructed comparator methods, MITRE ATT\&CK requirements test, network feature-profile evaluation, Windows event-availability replay, and labeled Windows profile experiments. No human participants were recruited and no employer data were used.

## Repository contents

|File or directory|Purpose|
|-|-|
|`pcmf\\\\\\\_v2.py`, `scenarios.json`|Original finite-catalogue model and synthetic decision study (24 scenarios, 2,880 problems)|
|`compare\\\\\\\_methods.py`, `kern\\\\\\\_replication.py`|Comparative methods, including adapted budgeted uncertainty and greedy covering, and reconstructed logging-selection example|
|`attack\\\\\\\_requirements.py`, `attack\\\\\\\_requirements.csv`|External requirements mapping, conjunctive extension and sensitivity tests|
|Root CSVs, run logs and JSON manifests|Archived synthetic, requirements and comparator outputs|
|`pcmf\\\\\\\_independent\\\\\\\_optimizer\\\\\\\_check.py`, `PCMF\\\\\\\_Independent\\\\\\\_Optimizer\\\\\\\_Check.csv`|Separate implementation check using archived synthetic inputs|
|`event\\\\\\\_validation/`|Network benchmark and Windows question-availability replay, with input hashes and recorded outputs|
|`labeled\\\\\\\_validation/`|SILRAD and LMD labeled-profile experiments and Windows-APT label audit|
|`make\\\\\\\_figures.py`, `figures/`|Figure generation and archived figures 1–5; figure 6 is in `event\\\\\\\_validation/`|
|`final\\\\\\\_output\\\\\\\_audit.csv`, `final\\\\\\\_arithmetic\\\\\\\_audit.txt`|Historical computational rerun and arithmetic-check records|
|`review\\\\\\\_protocol.md`, `review\\\\\\\_sources.csv`, `final\\\\\\\_reference\\\\\\\_crosswalk.csv`, `literature\\\\\\\_reference\\\\\\\_ledger.csv`|Targeted literature search history and source ledger (the last contains the latest 66 references; the crosswalk and earlier ledger are historical)|
|`CITATION.cff`, `THIRD-PARTY-NOTICES.md`|Citation metadata and third-party source attribution, license scope and outstanding permissions|
|`checksums.sha256`|SHA-256 hashes of the distributed files, excluding the checksum file itself|

## Reproduce the synthetic and requirements-based experiments

Tested with Python 3.13.5; dependencies are pinned in `requirements.txt`. Work in a copy of the repository because scripts overwrite archived outputs beside themselves. From PowerShell in the repository root:

```powershell
py -m pip install -r requirements.txt
py .\\\\\\\\pcmf\\\\\\\_v2.py
py .\\\\\\\\compare\\\\\\\_methods.py
py .\\\\\\\\attack\\\\\\\_requirements.py
py .\\\\\\\\kern\\\\\\\_replication.py
py .\\\\\\\\pcmf\\\\\\\_independent\\\\\\\_optimizer\\\\\\\_check.py .
py .\\\\\\\\make\\\\\\\_figures.py
```

`pcmf\\\\\\\_independent\\\\\\\_optimizer\\\\\\\_check.py` uses a separately implemented finite-catalogue check. All 2,880 feasibility and objective comparisons agreed; one equal-cost tie produced a different optimal profile. The historical rerun audit recorded 21 identical output files and 50 arithmetic/structural checks. The latter also covered manuscript preservation and earlier citation numbering, and its report is supplied as a historical record rather than a portable full-document audit. These checks do not establish independent peer validation.

## External benchmark data and reproduction

Raw third-party datasets are intentionally not redistributed. Download the exact source versions independently, check applicable terms and compare the input hashes in the manifests. Keep the files in a separate local data directory, not in this repository. Do not execute any archive contents.

|Dataset|Source|Input details|
|-|-|-|
|NSL-KDD derived distribution|https://doi.org/10.5281/zenodo.17424143|`KDDTrain+.txt`, `KDDTest+.txt`; see `event\\\\\\\_validation/input\\\\\\\_manifest.csv`. Noncanonical test copy; service field excluded.|
|OTRF Security Datasets|https://github.com/OTRF/Security-Datasets|Atomic Windows archive files listed in `event\\\\\\\_validation/input\\\\\\\_manifest.csv`. Exact source revision was not independently established; supplied bytes and archive-member hashes are documented.|
|SILRAD-1.0|https://doi.org/10.5281/zenodo.17104902|Original ZIP in `labeled\\\\\\\_validation/input\\\\\\\_manifest.csv`.|
|LMD-2023|https://github.com/ChristosSmiliotopoulos/Lateral-Movement-Dataset--LMD\_Collections|Processed evaluated CSV, `full-csv(Evaluated Titles).csv`, from authors' linked dataset collection. Hash in `labeled\\\\\\\_validation/input\\\\\\\_manifest.csv`.|
|Windows-APT 2025 v4|https://doi.org/10.17632/b8fmtzvpy8.4|Original ZIP in `labeled\\\\\\\_validation/input\\\\\\\_manifest.csv`; attribution audit only.|

Follow the instructions in `event\\\\\\\_validation/README.md` and `labeled\\\\\\\_validation/README.md` for commands, expected input files, environment versions and interpretation. Both directories include all recorded output tables. Older notes within those documents describe their respective experimental stages; the labeled Windows experiments were subsequently completed.

## Interpretation and limitations

* Exposure scores are constructed proxies, not measurements of privacy harm. The synthetic optimization is exact only under the stated assumptions and uncertainty set.
* The ATT\&CK benchmark checks mapped requirements, not detector performance. The Windows replay checks field availability for predefined questions; it does not establish malicious/benign event-level accuracy. Packet captures were inventoried, not replayed.
* The labeled network and Windows holdout experiments did not produce a profile meeting both declared acceptance criteria. LMD labels are rule-derived; Windows-APT attribution is not independent binary ground truth. These negative results are retained.
* The literature review is targeted, not a completed systematic database review. Full-text claim verification and exhaustive subscription-database screening remain limited. The reference ledger records bibliographic identity and topical relevance, not a guarantee of every citation claim.
* Experimental source code and archived numerical outputs are retained from the latest submission-review audit package, without modifying the scientific algorithms. Reproducing the exact historical datasets may require obtaining the originally supplied files; matching names alone is insufficient.

## Citation, disclosure and rights

Repository: https://github.com/aaron8989/PCMF. The version identified in [CITATION.cff](CITATION.cff) is 1.0.0 (planned release tag `v1.0.0`). Please cite the versioned release when available and cite the associated manuscript separately. Version 1.0.0 of the PCMF research code, computational results, and reproducibility materials is permanently archived on Zenodo and available at https://doi.org/10.5281/zenodo.25068140. The author is responsible for the research and its interpretation.

## Licensing

Copyright © 2026 Aaron House (original copyrightable contributions).

* Original software code: [MIT License](LICENSE).
* Original non-software documentation, figures, synthetic research inputs and original research output tables: [CC BY 4.0](LICENSE-DATA.md), to the extent of the author's rights.
* Third-party materials, including externally sourced descriptions, data and any adapted source material, are excluded from these grants and remain subject to their respective terms. See [LICENSE-DATA.md](LICENSE-DATA.md) for scope and exclusions and [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) for source credits, license terms and outstanding permissions. The LMD permission request, exact historical OTRF terms, and separate upstream comparator software terms remain unresolved. Public access to this repository does not establish permission to use or redistribute third-party materials. Only material for which the necessary rights are held may be publicly distributed; see the notices for the current status and restrictions.

No raw datasets, manuscript, cover letter, correspondence information or editorial-only audit files are included.

