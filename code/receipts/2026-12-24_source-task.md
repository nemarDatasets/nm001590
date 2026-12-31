# Source task (BAL01-BAL05) of each recording folder

**Claim.** On nm001590 `main`, all 669 recordings are labelled `task-rest` (a placeholder, per the README) and nothing in the release gives each folder's source task. Folder `sub-<NNN>` is the source recording with `selection_index` NNN - 1. This gives BAL01 for `sub-001` to `sub-129`, BAL02 for `sub-130` to `sub-252`, BAL03 for `sub-253` to `sub-392`, BAL04 for `sub-393` to `sub-531` and BAL05 for `sub-532` to `sub-669`. The PR head writes this mapping into the new `participants.tsv` column `source_task`.

**Source.**
- nm001590 `main` ac1b5cbf3b2814a62ae753eae80f200acead90d3: every `sub-*/eeg/*_task-rest_eeg.json` (`EEGChannelCount`, `Manufacturer`, `RecordingDuration`), the size in the annex key of every `*_task-rest_eeg.eeg`, and the list of `*_events.tsv`. No signal file was read.
- `participants.tsv` at the PR head (the commit before the receipt commit).
- Zenodo record 10.5281/zenodo.21982978 (version 1.0.0 of 10.5281/zenodo.21982977, the release's `SourceDatasets`): `README.md` (task table: code, task, eligible recordings) and `input_recording_manifest.parquet` inside `eegaware-eeg-derivatives-1.0.0-features-bal02-aperiodic.zip`, `-bal03-aperiodic.zip` and `-bal04-aperiodic.zip`. All 4 files have an md5 equal to the record's checksum. The source README describes `selection_index` as "Stable recording order in the selected cohort". The BAL01 and BAL05 manifests (in archives of 299 MB and 85 MB) were not read.

**Method** (`2026-12-24_source-task.py`; pandas, pyarrow).
- Samples per NEMAR recording = `.eeg` bytes (annex key) / (`EEGChannelCount` x 4). The script checks that the division is exact and that it equals `RecordingDuration` x 128 + 1 for all 669.
- For each of the BAL02/BAL03/BAL04 manifests, each row is compared with folder `selection_index` + 1: `sample_count` vs samples, `channel_count` vs `EEGChannelCount`, and `continuous_block_count` > 1 vs a boundary `events.tsv` being present. As a control, the same sample-count comparison is repeated with the manifest placed at every other start folder of the same channel count, and the largest number of equal rows is reported.
- The folders not covered by these three manifests form two contiguous ranges. The first is assigned BAL01 and the last BAL05. Their sizes are compared with the source README counts, and their channel counts and manufacturers are listed.
- `participants.tsv` at the PR head is compared with the mapping, and its other columns with `main`.

**Result** (script output):

```
nm001590 origin/main: ac1b5cbf3b2814a62ae753eae80f200acead90d3 | HEAD: 130b474ffd230c6405d2394410256184e367b718
Zenodo 10.5281/zenodo.21982978 README.md: md5 = record: True
Zenodo 10.5281/zenodo.21982978 eegaware-eeg-derivatives-1.0.0-features-bal02-aperiodic.zip: md5 = record: True
Zenodo 10.5281/zenodo.21982978 eegaware-eeg-derivatives-1.0.0-features-bal03-aperiodic.zip: md5 = record: True
Zenodo 10.5281/zenodo.21982978 eegaware-eeg-derivatives-1.0.0-features-bal04-aperiodic.zip: md5 = record: True
Zenodo README task table: {'BAL01': ('CogniFit', 129), 'BAL02': ('Attention Robots', 123), 'BAL03': ('Attention Slackline Level 1', 140), 'BAL04': ('Attention Slackline Level 6', 139), 'BAL05': ('Attention Slackline Level 11', 138)}

NEMAR recordings: 669, folders 1-669 contiguous: True; .eeg samples = RecordingDuration x 128 + 1: 669

Manifest row i -> folder sub-<selection_index + 1>
| task   |   manifest_rows | selection_index   | index_contiguous   | folders   |   samples_equal |   channels_equal |   events_tsv_iff_blocks_gt_1 |   max_samples_equal_at_other_offsets |   participants |
|:-------|----------------:|:------------------|:-------------------|:----------|----------------:|-----------------:|-----------------------------:|-------------------------------------:|---------------:|
| BAL02  |             123 | 129-251           | True               | 130-252   |             123 |              123 |                          123 |                                    1 |            123 |
| BAL03  |             140 | 252-391           | True               | 253-392   |             140 |              140 |                          140 |                                   27 |            140 |
| BAL04  |             139 | 392-530           | True               | 393-531   |             139 |              139 |                          139 |                                   30 |            139 |

folders not covered by the three manifests: ['1-129 (129)', '532-669 (138)']

Source task per folder (BAL01/BAL05: the folders before/after the manifests)
| source_task   | task (Zenodo README)         | folders   |   Zenodo README count |   recordings |   channels | manufacturer   |   min_duration_s |   max_duration_s |   events_tsv |
|:--------------|:-----------------------------|:----------|----------------------:|-------------:|-----------:|:---------------|-----------------:|-----------------:|-------------:|
| BAL01         | CogniFit                     | 1-129     |                   129 |          129 |         14 | Emotiv         |             1059 |             3240 |           10 |
| BAL02         | Attention Robots             | 130-252   |                   123 |          123 |         14 | Emotiv         |              275 |              319 |           17 |
| BAL03         | Attention Slackline Level 1  | 253-392   |                   140 |          140 |         29 | CGX            |              305 |              309 |            0 |
| BAL04         | Attention Slackline Level 6  | 393-531   |                   139 |          139 |         29 | CGX            |              305 |              309 |            0 |
| BAL05         | Attention Slackline Level 11 | 532-669   |                   138 |          138 |         29 | CGX            |              305 |              309 |            0 |

participants.tsv (HEAD) source_task = this mapping: 669 of 669; other columns unchanged from origin/main: True
```

**Coverage.** 669 of 669 recording folders (sidecars and annex keys), 402 of 402 rows of the BAL02-BAL04 manifests, and 669 of 669 `participants.tsv` rows. BAL01 and BAL05 (267 folders) are assigned by position: before and after the 402 matched folders. They are not matched row by row because their manifests were not read.
