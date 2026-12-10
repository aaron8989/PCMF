# Third-party notices and data provenance

**PCMF research reproducibility materials — 10 December 2026**

Original contributions are covered by the repository's `LICENSE` and `LICENSE-DATA.md` only to the extent of the author's rights. Those grants do not extend to third-party material. No raw third-party datasets are distributed here. Source links, input and member hashes, independent analysis code, derived mappings and reported results are provided for reproducibility. A published license is not a warranty of upstream ownership or the accuracy of a derivative dataset.

## Data sources

| Source and attribution | Published terms / status | Use and changes in PCMF |
| --- | --- | --- |
| Saad (2025), *NSL-KDD Dataset*, v1, Zenodo. [DOI](https://doi.org/10.5281/zenodo.17424143). Original NSL-KDD: Tavallaee et al. (2009), [DOI](https://doi.org/10.1109/CISDA.2009.5356528). | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) on the [specific Zenodo record](https://zenodo.org/records/17424143). Upstream rights and canonical equivalence are not independently established. | Derived train/test files analyzed, anomalous service feature omitted, profile metrics calculated; no raw records redistributed. |
| Open Threat Research Forge, *Security Datasets*. [Repository](https://github.com/OTRF/Security-Datasets). Copyright (c) 2021 Open Threat Research Forge. | [MIT license file](https://github.com/OTRF/Security-Datasets/blob/master/LICENSE) on the repository's master branch; README licensing wording is inconsistent with that file. Exact archived source revision and dataset-specific terms are not established. | Atomic Windows archive inventory, field-availability and serialization measurements; no raw events or packet payloads redistributed. |
| Jamil (2025), *SILRAD: Sysmon Dataset for Ransomware Analysis*, SILRAD-1.0, Zenodo. [DOI](https://doi.org/10.5281/zenodo.17104902). Related paper: Ispahany et al., [DOI](https://doi.org/10.48550/arXiv.2501.01089). | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) on the [specific Zenodo record](https://zenodo.org/records/17104902). | Duplicate predictor hashes screened and restricted feature profiles evaluated; aggregate metrics only. |
| Smiliotopoulos, C., and Kambourakis, G. (2023), *Lateral Movement Datasets (LMD Dataset Collections)*. [Repository](https://github.com/ChristosSmiliotopoulos/Lateral-Movement-Dataset--LMD_Collections). Related article: Smiliotopoulos, Kambourakis and Barbatsalou (2023), [DOI](https://doi.org/10.1007/s10207-023-00725-8). | No explicit dataset license identified in the reviewed repository listing. Permission requested from Dr. Christos Smiliotopoulos on 10 December 2026; no response or grant is recorded as of preparation of this notice. | Processed evaluated CSV used, classes merged for analysis, restricted predictor groups and temporal partitions evaluated. Only aggregate findings and original analysis code are included. This is not a verified canonical raw release. |
| Mozaffari, M., Yazdinejad, A., and Dehghantanha, A. (2026), *Windows-APT 2025: A Dataset for APT-Inspired Attack Scenarios on Windows Systems*, v4, Mendeley Data. [DOI](https://doi.org/10.17632/b8fmtzvpy8.4). | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) on the [version 4 record](https://data.mendeley.com/datasets/b8fmtzvpy8/4). | Attribution audit only; no binary ground-truth claims or raw data redistribution. |

Exact analyzed file hashes and provenance limitations are in `event_validation/input_manifest.csv`, `event_validation/archive_inventory.csv`, and `labeled_validation/input_manifest.csv`. Refer to the subdirectory README files for methods and dataset acquisition details. Where source-derived material is licensed under CC BY 4.0, retain attribution, license links and the indicated changes.

## MITRE ATT&CK®

`attack_requirements.csv` includes source-derived analytic identifiers and summarized telemetry descriptions; the PCMF stream, atom, grade, context mappings and numerical evaluations are research adaptations, not MITRE-endorsed requirements. Source links are recorded in the CSV. See the [ATT&CK terms of use](https://attack.mitre.org/resources/terms-of-use/) and [MITRE license text](https://github.com/mitre-attack/attack-stix-data/blob/master/LICENSE.txt).

### MITRE license and copyright notice

The MITRE Corporation (MITRE) hereby grants you a non-exclusive, royalty-free license to use ATT&CK® for research, development, and commercial purposes. Any copy you make for such purposes is authorized provided that you reproduce MITRE's copyright designation and this license in any such copy.

“© 2026 The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation.”

ATT&CK is not a guarantee of comprehensive defensive coverage. No MITRE endorsement is implied. The original terms and disclaimers are available at the links above.

## Published comparator reconstruction

Kern, M., Landauer, M., Skopik, F., and Weippl, E. (2024). A logging maturity and decision model for the selection of intrusion detection cyber security solutions. *Computers & Security*, 141, 103844. [DOI](https://doi.org/10.1016/j.cose.2024.103844). Copyright © 2024 the authors; the [author-hosted published article](https://www.skopik.at/ait/2024_cose-logging.pdf) identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

`kern_replication.py` contains transcribed/adapted factual inputs from Tables 4–6 and a reconstruction of the published method. `kern_replication_results.csv` and `kern_shared_inputs.csv` contain the resulting historical scores and illustrative hard-floor comparison. These are adaptations, not original published tables or current product claims. The associated [implementation repository](https://github.com/d3tect/d3tect-solutions) was used for comparison in the research; its separate software license has not been verified. No grant of rights in upstream software is asserted. The repository's MIT grant applies only to the author's original code, not source-derived material governed by other terms.

Other published methods and source descriptions are credited in script comments and the literature ledger. Third-party package dependencies are installed separately and retain their own licenses.

## Release status

The LMD permission request is outstanding. Neither public availability, attribution, nor this notice establishes permission from the rights holders. Exact historical OTRF terms, separate upstream comparator software terms, and the author's rights in original contributions also remain subject to confirmation. Any public release or archival deposit must be limited to materials for which the necessary distribution rights are held. Availability of the repository does not establish third-party permission or expand the scope of the licenses. This notice is not a legal certification or evidence of permission granted.
