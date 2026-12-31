"""nm001590: source task (BAL01-BAL05) of each sub-<NNN> recording folder (receipt).

python 2026-12-24_source-task.py <nm001590 clone> <Zenodo 21982977 dir: record.json + files/>

Reads only the paths given: git-tracked sidecars and annex pointers of the clone (origin/main, and
participants.tsv at HEAD), and from the Zenodo record its README.md and the
input_recording_manifest.parquet of the BAL02, BAL03 and BAL04 feature archives. Prints counts only.
"""

import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pandas as pd

clone, zenodo = (Path(p) for p in sys.argv[1:3])
SFREQ, BYTES = 128, 4  # eeg.json SamplingFrequency; float32 .eeg (bytes = samples x channels x 4, checked)
MANIFESTS = {t: f"eegaware-eeg-derivatives-1.0.0-features-{t.lower()}-aperiodic.zip" for t in ("BAL02", "BAL03", "BAL04")}


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(clone), *args], capture_output=True, text=True, check=True).stdout


record = json.loads((zenodo / "record.json").read_text())
md5 = {f["key"]: f["checksum"].removeprefix("md5:") for f in record["files"]}
print("nm001590 origin/main:", git("rev-parse", "origin/main").strip(), "| HEAD:", git("rev-parse", "HEAD").strip())
for name in ["README.md", *MANIFESTS.values()]:
    print(f"Zenodo {record['doi']} {name}: md5 = record:", hashlib.md5((zenodo / "files" / name).read_bytes()).hexdigest() == md5[name])

# Zenodo README task table: | `bal01` / `BAL01` | CogniFit | 129 |
readme = (zenodo / "files" / "README.md").read_text()
tasks = {code: (name, int(n)) for code, name, n in
         re.findall(r"^\| `bal0\d` / `(BAL0\d)` \| ([^|]+?) \| (\d+) \|$", readme, flags=re.M)}
print("Zenodo README task table:", tasks)

tracked = set(git("ls-files").split())
rows = []
for stem in sorted(p.removesuffix("_eeg.json") for p in tracked if p.endswith("_task-rest_eeg.json")):
    side = json.loads(git("show", f"origin/main:{stem}_eeg.json"))
    eeg_bytes = int(re.search(r"-s(\d+)--", git("cat-file", "-p", f"origin/main:{stem}_eeg.eeg")).group(1))
    n_ch = side["EEGChannelCount"]
    assert eeg_bytes % (n_ch * BYTES) == 0, stem
    rows.append(dict(folder=int(stem.split("/")[0].removeprefix("sub-")), channels=n_ch,
                     manufacturer=side["Manufacturer"], samples=eeg_bytes // (n_ch * BYTES),
                     duration=side["RecordingDuration"], events_tsv=f"{stem}_events.tsv" in tracked))
nemar = pd.DataFrame(rows).set_index("folder")
print(f"\nNEMAR recordings: {len(nemar)}, folders {nemar.index.min()}-{nemar.index.max()} contiguous: "
      f"{list(nemar.index) == list(range(1, len(nemar) + 1))}; .eeg samples = RecordingDuration x {SFREQ} + 1: "
      f"{(nemar.samples == nemar.duration * SFREQ + 1).sum()}")

nemar["source_task"] = None
summary = []
for task, archive in MANIFESTS.items():
    with zipfile.ZipFile(zenodo / "files" / archive) as z:
        m = pd.read_parquet(io.BytesIO(z.read(f"features/{task}/aperiodic/input_recording_manifest.parquet")))
    assert set(m.task_id) == {task}, archive
    folders = m.selection_index + 1
    at = nemar.loc[folders]
    # same comparison with the manifest placed at every other start folder of the same channel count
    same_ch = nemar.index[nemar.channels == m.channel_count.iloc[0]]
    other = [(nemar.samples.reindex(range(s, s + len(m))).to_numpy() == m.sample_count.to_numpy()).sum()
             for s in same_ch if s != folders.min() and s + len(m) - 1 <= same_ch.max()]
    nemar.loc[folders, "source_task"] = task
    summary.append(dict(
        task=task, manifest_rows=len(m), selection_index=f"{m.selection_index.min()}-{m.selection_index.max()}",
        index_contiguous=m.selection_index.is_unique and m.selection_index.max() - m.selection_index.min() + 1 == len(m),
        folders=f"{folders.min()}-{folders.max()}",
        samples_equal=int((at.samples.to_numpy() == m.sample_count.to_numpy()).sum()),
        channels_equal=int((at.channels.to_numpy() == m.channel_count.to_numpy()).sum()),
        events_tsv_iff_blocks_gt_1=int((at.events_tsv.to_numpy() == (m.continuous_block_count > 1).to_numpy()).sum()),
        max_samples_equal_at_other_offsets=max(other), participants=m.subject_id.nunique(),
    ))
print("\nManifest row i -> folder sub-<selection_index + 1>\n" + pd.DataFrame(summary).to_markdown(index=False))

rest = nemar.index[nemar.source_task.isna()]
blocks = [list(g) for _, g in pd.Series(rest).groupby(pd.Series(rest).diff().ne(1).cumsum())]
print("\nfolders not covered by the three manifests:", [f"{b[0]}-{b[-1]} ({len(b)})" for b in blocks])
first, last = blocks
nemar.loc[first, "source_task"], nemar.loc[last, "source_task"] = "BAL01", "BAL05"

table = nemar.groupby("source_task").agg(
    folders=("channels", lambda s: f"{s.index.min()}-{s.index.max()}"), recordings=("channels", "size"),
    channels=("channels", lambda s: "/".join(map(str, sorted(set(s))))),
    manufacturer=("manufacturer", lambda s: "/".join(sorted(set(s)))),
    min_duration_s=("duration", lambda s: round(s.min())), max_duration_s=("duration", lambda s: round(s.max())),
    events_tsv=("events_tsv", "sum"))
table.insert(0, "task (Zenodo README)", [tasks[t][0] for t in table.index])
table.insert(2, "Zenodo README count", [tasks[t][1] for t in table.index])
print("\nSource task per folder (BAL01/BAL05: the folders before/after the manifests)\n" + table.to_markdown())

head = pd.read_csv(io.StringIO(git("show", "HEAD:participants.tsv")), sep="\t", dtype=str)
if "source_task" in head.columns:
    got = head.set_index(head.participant_id.str.removeprefix("sub-").astype(int)).source_task
    print(f"\nparticipants.tsv (HEAD) source_task = this mapping: {(got == nemar.source_task).sum()} of {len(nemar)}; "
          f"other columns unchanged from origin/main: "
          f"{head.drop(columns='source_task').equals(pd.read_csv(io.StringIO(git('show', 'origin/main:participants.tsv')), sep=chr(9), dtype=str))}")
