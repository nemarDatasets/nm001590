[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm001590-blue)](https://doi.org/10.82901/nemar.nm001590)

# EEG Dataset for ADHD Research in Children and Adolescents: Preprocessed Task Recordings and Seven Families of Aligned Features

## Overview

This NEMAR BIDS derivative contains 669 sequential recording-level subjects (`sub-001` through `sub-669`), 0 sessions, and 669 continuous preprocessed BrainVision EEG recordings. The recordings total exactly 126.291953125 hours and are sampled at 128.0 Hz. Each recording is represented by one `.eeg`, `.vhdr`, and `.vmrk` file, an EEG JSON sidecar, a channel table, CapTrak channel/electrode/coordinate-system metadata, and a subject-level scans table. Twenty-seven recordings also contain boundary event files.

Although the full upstream resource title is preserved as the dataset `Name`, this BIDS deposit contains only the 669 continuous preprocessed BrainVision EEG recordings converted from 128 Hz MNE-FIF, with CapTrak channel/electrode/coordsystem metadata and 27 boundary `events.tsv` files. It contains none of the seven families of aligned EEG feature tables (115 feature definitions/templates across 107,478,560 records), aligned 2/4/8/16 s analysis windows, calculation-state, quality, or eligibility records, or upstream participant/task/diagnosis linkage tables. Those materials are available from Zenodo `10.5281/zenodo.21982977`: https://doi.org/10.5281/zenodo.21982977.

## Task label and source tasks

All 669 recordings carry the BIDS entity `task-rest` and `"TaskName": "rest"` solely as a uniform conversion placeholder. During sequential conversion to `sub-001` through `sub-669`, the per-recording source task codes BAL01–BAL05 were not decoded into separate BIDS `task-*` entities. There is no dedicated resting-state acquisition in either BALLADEER v2 or Zenodo `21982977`. The source task inventory is BAL01 (CogniFit cognitive assessment), BAL02 (Attention Robots), BAL03 (Attention Slackline level 1), BAL04 (Attention Slackline level 6), and BAL05 (Attention Slackline level 11).

## Source task per recording (added in 1.0.7)

The `source_task` column of `participants.tsv` gives the source task code of the recording in each folder. Folder `sub-<NNN>` holds the recording with `selection_index` NNN - 1 in the source deposit's `input_recording_manifest.parquet` tables (Zenodo `10.5281/zenodo.21982977`, one table per task and feature family).

| Source task | Task (source README) | Folders | Recordings |
| --- | --- | --- | ---: |
| BAL01 | CogniFit | `sub-001` to `sub-129` | 129 |
| BAL02 | Attention Robots | `sub-130` to `sub-252` | 123 |
| BAL03 | Attention Slackline Level 1 | `sub-253` to `sub-392` | 140 |
| BAL04 | Attention Slackline Level 6 | `sub-393` to `sub-531` | 139 |
| BAL05 | Attention Slackline Level 11 | `sub-532` to `sub-669` | 138 |

For BAL02, BAL03 and BAL04, every manifest row has the same sample count and channel count as folder `selection_index` + 1, and that folder has a boundary `events.tsv` exactly when the row lists more than one continuous block. BAL01 and BAL05 are the folders before and after these 402. Their numbers (129 and 138) equal the source README's counts, and their channel counts (14 and 29) match the headsets in the table below. The `task-rest` file entity and `TaskName` are unchanged. Receipt: `code/receipts/2026-12-24_source-task.md`.

## Hardware and recording inventory

The corrected device attribution and channel split are:

| Device and source tasks | Channels | Recordings |
| --- | ---: | ---: |
| Emotiv EPOC+ / EPOC X saline wet headsets; BAL01 and BAL02 | 14 | 252 |
| CGX Quick-32r dry wireless headset; BAL03–BAL05 Attention Slackline | 29 | 417 |

The Emotiv headsets were originally operated at 64–256 Hz, whereas the CGX headset was originally operated at 500 Hz. All recordings in this deposit share a 128.0 Hz sampling rate after preprocessing; that common rate does not establish device equivalence.

## Preprocessing

The preprocessing documented by the companion workflow, Sanchis et al., *EEG Preprocessing Software for ADHD Research in Children and Adolescents*, and the source deposit (Zenodo `10.5281/zenodo.21982977`) was applied continuously within recording blocks, without filtering across recording gaps. It comprised a 0.5–40 Hz band-pass filter, resampling to 128 Hz, interpolation of label-blind approved bad channels, and a common average reference. Hardware conditioning in the raw BALLADEER recordings additionally included EmotivPRO fifth-order Sinc and notch filters for Emotiv recordings and minimal hardware filtering for CGX recordings. Twenty-seven files include `BAD boundary` / `EDGE boundary` events marking discontinuities between blocks.

## Cohort and participant metadata

The source BALLADEER cohort recruited 164 children and adolescents aged 6–18 years: 62 participants with DSM-5 clinical ADHD diagnoses and 102 neurotypical comparison participants (detailed demographic and sex distributions are reported in Sanchis et al.). The Zenodo `21982977` derived curation contains 156 unique participants and 669 eligible recordings. Recruitment group and assessment-derived status remain distinct in the upstream metadata; comparison participants should not automatically be interpreted as clinically confirmed healthy controls.

This conversion stores each eligible continuous recording as a separate sequential subject directory. Accordingly, `participants.tsv` has 669 recording-level rows, and all demographic and group fields are set to `n/a`; per-recording participant linkage, task code, and ADHD/comparison status require the upstream metadata archive.

## Provenance and ethics

This derivative is linked to Zenodo `10.5281/zenodo.21982977`, the companion workflow Sanchis et al., *EEG Preprocessing Software for ADHD Research in Children and Adolescents*, and BALLADEER v2 at Figshare `10.6084/m9.figshare.28676042.v2`. The associated publication is Sanchis et al., *Scientific Data* (2026), DOI `10.1038/s41597-026-06758-7`, PMCID `PMC13009486`.

Ethical approvals were obtained from the University of Alicante (UA-2023-05-17_1) and the Alicante Institute for Health and Biomedical Research (ISABIAL; PI2022-139). Parents or legal guardians provided written consent for participation, data collection, and public sharing of anonymized data.

## Directory layout

```text
.
├── CHANGES
├── LICENSE
├── README
├── dataset_description.json
├── participants.json
├── participants.tsv
├── sub-*/
│   ├── sub-*_scans.tsv
│   └── eeg/
│       ├── sub-*_space-CapTrak_coordsystem.json
│       ├── sub-*_space-CapTrak_electrodes.json
│       ├── sub-*_space-CapTrak_electrodes.tsv
│       ├── sub-*_task-rest_channels.tsv
│       ├── sub-*_task-rest_eeg.eeg
│       ├── sub-*_task-rest_eeg.json
│       ├── sub-*_task-rest_eeg.vhdr
│       ├── sub-*_task-rest_eeg.vmrk
│       └── sub-*_task-rest_events.tsv/json (for 27 recordings)
├── .bidsignore
└── .gitignore
```

All 669 subject directories contain the listed EEG recording, sidecar, channel, CapTrak, and scans files. The event TSV/JSON pair is present only for the 27 recordings with marked boundaries.

## References

- Zenodo source deposit: https://doi.org/10.5281/zenodo.21982977
- Companion preprocessing workflow: Sanchis et al., *EEG Preprocessing Software for ADHD Research in Children and Adolescents*
- BALLADEER v2: https://doi.org/10.6084/m9.figshare.28676042.v2
- Sanchis et al., *Scientific Data* (2026): https://doi.org/10.1038/s41597-026-06758-7 (PMC13009486)
- MNE-BIDS: Appelhoff et al. (2019), https://doi.org/10.21105/joss.01896
- EEG-BIDS: Pernet et al. (2019), https://doi.org/10.1038/s41597-019-0104-8
