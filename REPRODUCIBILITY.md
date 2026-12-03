# Reproducibility map — LEBRE v0.52-r1 through v0.56

Sections 0–7 cover v0.52-r1; sections 8–10 cover the promoted v0.53–v0.55; section 11 records the unpromoted v0.56 line.

Every number in the v0.52 specification, revision 1 (`docs/architecture/pdf/LEBRE_ARCHITECTURE_v0.52_SPEC_r1_{EN,PTBR}.pdf`), traces to a script, its inputs and its outputs listed here. All paths are relative to the repository root. The spec builder reads the numbers from the output files at build time (`docs/architecture/pdf_source/v052_data.py`); no number is typed by hand.

## 0. Before re-running anything

1. **Environment:**
   - Python 3.11 with `environment/requirements-research.txt`;
   - **pandas must be 2.2.3**: pandas ≥ 3 makes `to_numpy()` arrays read-only and breaks the frozen data loader;
   - toolchains as in `environment/TOOLCHAIN.md`.
2. **Restore the artifacts kept out of git** (`docs/research/ARTIFACTS_MANIFEST.tsv`):
   - experiment outputs: unzip the parts of the public archive `lebre-research-v0.52-r1-artifacts-part*.zip` (Zenodo, [doi:10.5281/zenodo.23082357](https://doi.org/10.5281/zenodo.23082357); this DOI resolves to the latest, complete version) at the repository root; part 1 (reserve 3) is enough for the smoke reproduction. The archive is built by `scripts/make_artifact_archive.py`; `docs/research/ARCHIVE_CONTENTS.tsv` lists every file as IDENTICAL, FILTERED (entries of Silverbox and Cascaded Tanks removed, since their licences do not allow redistribution under CC-BY-4.0) or EXCLUDED (firmware build outputs, rebuilt from source);
   - raw data: `python scripts/download_data.py`. It runs the frozen download script, restores the two frozen records that script rewrites (`data/external_v052/MANIFEST.csv`, `SHA256SUMS.txt`) and compares every downloaded file with its frozen hash. ONS keeps updating the files of the current period; the check fails only if a file read by the loaders (ONS hourly 2015-2025, CAMELS-BR, BDG2) differs;
   - toolchains: `environment/TOOLCHAIN.md`.

   Tested on 2026-10-01 from a clean clone, the archive and a fresh download: 235 of the 237 frozen data files were byte-identical (the 2 others are 2026 ONS files, outside the evaluation window), `verify_integrity.py` reported PASS and `reproduce_smoke.py` passed all four checks.
3. `python scripts/verify_integrity.py` checks all frozen SHA-256 manifests. It must report `PASS`.
4. `python scripts/reproduce_smoke.py` runs four checks:
   - configuration;
   - bit-exact re-run of the frozen model on reserve-3 series;
   - regeneration of the reserve-3 table;
   - C99 port versus Python.

   All four passed on 2026-09-29 (Windows 11, Python 3.11.9).

**Frozen code is never edited.** Later stages import the frozen modules. `configs/lebre_v052_canonical.json` is the canonical configuration; `experiments/LEBRE-V0.52-EXT-01/heldout2_cfg.py` asserts it equals the frozen definition.

**Held-out data (reserves).** The loader `experiments/LEBRE-V0.52-PROTO-01/data_v052.py` refuses reserve series unless called with `final=True`, which only pre-registered runs use. All three reserves are now consumed. Re-running them reproduces the published results, but it is not a new evaluation.

## 1. Data and splits

| What | Script | Output |
|---|---|---|
| Download of public datasets (ONS, CAMELS-BR, BDG2, Cascaded Tanks) with checksums | `experiments/LEBRE-V0.52-DATA-01/download_v052.py` | `data/external_v052/` (raw, out of git); `data/external_v052/MANIFEST.csv`, `SHA256SUMS.txt` |
| Development / held-out split by seeded permutations (seeds 5201–5203) | `experiments/LEBRE-V0.52-DATA-01/make_split_v052.py` | `SPLIT_V052.json` (+ SHA-256) |
| Reserve 2 and 3: next positions of the same permutations | `experiments/LEBRE-V0.52-HELDOUT-0{2,3}/select_reserve{2,3}.py` | `RESERVA2.json`, `RESERVA3.json` |

## 2. Development (spec §5–§12; not independent evidence)

| Result | Script (in `experiments/LEBRE-V0.52-PROTO-01/` unless noted) | Output |
|---|---|---|
| Measurements #3–#7 (synthetic, semi-synthetic, null batches, real development series) | `final3.py` … `final7.py`, `semi_synth*.py`, `null_batch.py` | `FINAL{3..7}_*.csv`, `DEV_LOG.md` |
| E-process simulation: type I and power, one-sided c | `sim_evidence.py` | reported in `DEV_LOG.md` (spec Fig. "Validity/Power") |
| Online oracle (information limit on smooth inputs) | `oracle_online.py` | `DEV_LOG.md` |
| Stress test of target gaps (hold + output contract) | `stress_gaps.py` | `STRESS_GAPS.csv` |
| Misadjustment note and verification | `experiments/LEBRE-V0.52-EXT-01/misadj_verify.py` | `MISADJ_VERIFY2.csv`, `MISADJUSTMENT_NOTE.md` |
| Development comparison incl. FITS, SparseTSF, TTM, Chronos-2 (1,000 points) | `comp_dev.py`, `chronos_dev.py`; `EXT-01/dev_comparators.py`, `ttm_tune_dev.py` | `COMP_DEV*.csv`, `EXT-01/DEV_COMP_*.csv`, `TTM_TUNE_DEV.csv` |
| Illustrative examples (evidence trace, recovered response, cost by component) | `experiments/LEBRE-V0.52-DOC-01/doc_examples.py` | `DOC_EXAMPLES.json`, `DOC_EXAMPLE_{A,B}.npz` |

## 3. Pre-registered evaluations on never-seen series (spec §13–§14)

Each folder contains the pre-registration (written and hashed before access), the run scripts, per-series predictions (`preds/`, out of git), logs, tables and a report.

| Evaluation | Folder | Run | Analysis → tables | Report |
|---|---|---|---|---|
| Reserve 1 (125 series; version without output safeguards) | `LEBRE-V0.52-HELDOUT-01` | `heldout_run.py`, `heldout_chronos.py` | `heldout_analysis.py` → `HELDOUT_TABLE_*.csv` | `HELDOUT_REPORT.md` |
| Reserve 2 (40 series; final version) | `LEBRE-V0.52-HELDOUT-02` | `heldout2_run.py`, `heldout2_chronos.py` | `heldout2_analysis.py` → `RESERVA2_*.csv` | `RESERVA2_REPORT.md` |
| Reserve 3 (60 series; ultralight, TTM, C port, MCU) | `LEBRE-V0.52-HELDOUT-03` | `heldout3_run.py`, `heldout3_ttm_chronos.py`, `heldout3_mcu.sh` | `heldout3_analysis.py` → `RESERVA3_*.csv` | `RESERVA3_REPORT.md` |

## 4. C99 port and simulated microcontroller (spec §15)

| Result | Script | Output |
|---|---|---|
| Host build of the port (float64, float32) | `experiments/LEBRE-V0.52-EXT-01/lebre_c/build_host.sh` (zig cc 0.16.0) | `lebre052_f{64,32}.dll` (out of git) |
| Equivalence on 29 development series | `EXT-01/equiv_test.py` | `EQUIV_TEST.csv` |
| Cortex-M4F firmware + Renode run (development series) | `EXT-01/mcu/build_run.sh <task> <tag>` | `EXT-01/mcu/uart_*.txt`, `size_*.txt` |
| Same on reserve 3 (pre-registered) | `HELDOUT-03/heldout3_mcu.sh` | `HELDOUT-03/mcu/r3_*.txt` |
| Cycle estimate from execution traces | `EXT-01/mcu/cycles_estimate.py`; `DOC-01/trace_breakdown.py` | `DOC-01/TRACE_BREAKDOWN.csv` |
| Per-block profile (documentation only) | `DOC-01/mcu_profile/build_profile.sh` | `DOC-01/mcu_profile/profile_*.txt` |

The Renode run scripts use a workdir without spaces (`/tmp/claude/lebre_mcu` in Git Bash, i.e. `%TEMP%\claude\lebre_mcu`). Renode fails on paths containing spaces.

## 5. Post-freeze checks included in r1 (spec §12, §16, §17)

| Result | Script (`experiments/LEBRE-V0.52-EXT-02/`) | Output / report |
|---|---|---|
| False-change control simulation (700 runs, seeds 8201…) | `fdr_sim.py` | `FDR_SIM_*.csv`, `FDR_SIM_REPORT.md` |
| Exploratory "all on" ablation on reserves 2 and 3 | `ablation_allon.py` | `ABL_ALLON_*.csv`, `ABL_ALLON_REPORT.md` |
| Literature audit, second round | protocol + log (no code) | `LIT_REVIEW_*.md`, `PRA_05_REPORT.md` |

The plan and script hashes were recorded before these runs (`HASHES_BEFORE_RUN.txt`).

## 6. Documents

| Document | Builder | Notes |
|---|---|---|
| v0.52 spec r1 (EN, PT-BR) | `docs/architecture/pdf_source/build_v052_spec.py` (+ `v052_text.py`, `v052_charts.py`, `v052_diagrams.py`, `v052_data.py`) | Needs Microsoft Edge (headless print) and internet access for KaTeX. **Byte-level** output is not reproducible, because the charts embed their generation timestamp; content and numbers are. Revision 0 is kept only as PDF/HTML with hashes (its builder was updated in place). |
| Paper (English, arXiv) | `paper/build.sh` (runs `paper/build_assets.py`, `pdflatex`, `bibtex`) | Every number, table and data figure is generated from the result files; `paper/arxiv_source.tar.gz` is the arXiv upload. |
| v0.53 spec (EN, PT-BR) | `docs/architecture/pdf_source/build_v053_spec.py` (+ `v053_text.py`, `v053_charts.py`, `v053_diagrams.py`, `v053_data.py`; imports the v0.52 template without changing it) | Same requirements as v0.52. Reads this repository and a checkout of the public LEBRE Lab (environment variable `LEBRE_LAB`, default a sibling folder `lebre-lab`); the document states the Lab commit it read. |
| Earlier specs (v0.1, v0.3.2, v0.51, v0.51-r1) | `docs/architecture/pdf_source/build_*.py` | Frozen with their manifests. |

## 7. Known reproducibility caveats

- The C float32 build reproduces the Python decision sequence on 90–97% of the series; elsewhere a decision near the threshold shifts by a few steps (rounding). The float64 build is exact.
- Foundation models (Chronos-2, TTM) were run on CPU with the package versions in `environment/requirements-research.txt`. Other versions or hardware may change their numbers slightly.
- Before publication, absolute paths of the original workstation were removed from 34 tracked files (`scripts/sanitize_local_paths.py`). Hard-coded directories in scripts became portable (`os.path.expanduser("~")`, the system temp dir, `/tmp` in Git Bash); logs show `<HOME>`. Ten of these files are listed in hash manifests; `docs/architecture/SANITIZATION_RECORD.tsv` maps their original to their sanitized SHA-256, and `scripts/verify_integrity.py` reports them as SANITIZED. No frozen model, analysis or result file was affected.

## 8. LEBRE v0.53

v0.53 was developed in the public **LEBRE Lab** ([github.com/Iquitim/lebre-lab](https://github.com/Iquitim/lebre-lab)) and promoted here by a pre-registered final evaluation.

| Step | Where | Output |
|---|---|---|
| Final-evaluation reserve (drawn 2026-10-05, before any v0.53 code; seeds 5311/5312 and the v0.52 permutations) | `experiments/LEBRE-V0.53-DATA-01/` (`make_split_v053.py`, `snapshot_v053.py`) | `SPLIT_V053.json` (+ SHA-256), `SNAPSHOT_SHA256SUMS.txt` (55 raw files in `data/external_v053/`, out of git) |
| Promoted code | `experiments/LEBRE-V0.53-PROTO-01/` at commit `4a2620e`; configuration `configs/lebre_v053_canonical.json` | tests: `python -m pytest experiments/LEBRE-V0.53-PROTO-01/tests` (104) |
| Development, validations 1 to 5, diagnostics (plans committed before each run) | LEBRE Lab: `analises/`, `diagnosticos/`, `scenarios/` (needs `LEBRE053_PROTO` pointing to a checkout of the prototype, ideally a git worktree at the commit recorded in each result) | `*_RESULTADO.md` and JSON per family |
| Tests without the reserve (loaders reproduce the Lab series value by value; mechanism reproduces a recorded MSE) | `experiments/LEBRE-V0.53-FINAL-01/teste_final_*.py` (need `LEBRE_LAB` and `LEBRE053_PROTO`) | printed checks |
| Final run (single, pre-registered) | `final_run.py` (v0.53, v0.52, reference, SARIMAX-X), `final_chronos.py` (Chronos-2) | `preds/`, `chronos/` |
| Analysis | `final_analise.py` | `FINAL_RESULTADO.md`, `final_resultado.json` |
| Reference addendum (after the result) | `adendo_sarimax_fx.py` | `ADENDO_SARIMAX_FX_RESULTADO.md` |
| Integrity | `docs/architecture/LEBRE_v0.53_SHA256SUMS.txt` (177 files), `LEBRE_v0.53_SPEC_r1_SHA256SUMS.txt` (specification, revision 1) | `python scripts/verify_integrity.py` |

**Caveats.** The reserve is consumed: re-running reproduces the published result, but it is not a new evaluation. Two fixes made during the run (reading the 2026 load by subsystem code; an exact-tie degenerate short series) are in `experiments/LEBRE-V0.53-FINAL-01/RUN_NOTAS.md`. Validations 4 and 5 of the Lab built the solar, wind and load families with a 30 h cycle instead of 24 h (errata in the Lab, `analises/ERRATA_SEASON_VALIDACOES_4_5.md`).

## 9. LEBRE v0.54

v0.54 was developed in the public **LEBRE Lab** and promoted here by a pre-registered final evaluation; a stress audit after the promotion led to errata 01.

| Step | Where | Output |
|---|---|---|
| Final-evaluation reserve (drawn 2026-10-10, before any v0.54 code; seeds 5421/5422 and the v0.52 permutations) | `experiments/LEBRE-V0.54-DATA-01/` (`make_split_v054.py`, `snapshot_v054.py`) | `SPLIT_V054.json` (+ SHA-256), `SNAPSHOT_SHA256SUMS.txt` (raw files in `data/external_v054/`, out of git) |
| Frozen code | `experiments/LEBRE-V0.54-PROTO-01/` at commit `f9906c4` (final evaluation run with `cfe72ce`, identical forecasts); configuration `configs/lebre_v054_canonical.json` | tests: `python -m pytest experiments/LEBRE-V0.54-PROTO-01/tests` (23; need `lebre==0.2.0`) |
| Development, validations 6 and 7, errata measurements, audit T10 (plans committed before each run) | LEBRE Lab: `analises/` (needs `LEBRE054_PROTO` pointing to a git worktree at the commit recorded in each result, and `LEBRE053_PROTO`) | `*_RESULTADO.md` and JSON per family |
| Rehearsal on spent series | `experiments/LEBRE-V0.54-FINAL-01/ensaio_v054.py` | `ENSAIO_RESULTADO.md` |
| Final run (single, pre-registered) and analysis | `final_run.py`, `final_chronos.py`, `final_analise.py` | `preds/`, `chronos/`, `FINAL_RESULTADO.md`, `final_resultado.json` |
| Stress audit (after the promotion) | `experiments/LEBRE-V0.54-AUDIT-01/` (`auditoria.py`, `analise_auditoria.py`) | `RELATORIO_AUDITORIA.md`, `analise_resultados.json` |
| Integrity | `docs/architecture/LEBRE_v0.54_SHA256SUMS.txt` (148 files), `LEBRE_v0.54_SPEC_SHA256SUMS.txt` (specification) | `python scripts/verify_integrity.py` |

**Caveats.** The reserve is consumed: re-running reproduces the published result, but it is not a new evaluation. The infrastructure failures of the run (child processes importing the v0.53 loader of the same name; Chronos-2 environment without `xlrd`) are in `experiments/LEBRE-V0.54-FINAL-01/RUN_NOTAS.md`. Validation 6 used 20 real and 50 synthetic series (two frozen files say 24 real; `docs/architecture/LEBRE_v0.54_FREEZE_ADDENDUM_01.md`).

## 10. LEBRE v0.55

v0.55 was developed in the public **LEBRE Lab** (rounds D1 to D4, the fixed bench with round D5, the confirmation C1) and validated and promoted here by pre-registered single runs on never-used real series.

| Step | Where | Output |
|---|---|---|
| Frozen code | `experiments/LEBRE-V0.55-PROTO-01/` at commit `b0522a0`, variant `B10`; configuration `configs/lebre_v055_canonical.json` | tests: `python -m pytest experiments/LEBRE-V0.55-PROTO-01/tests` (41; v0.54 copies checked by `SHA256_COPIAS.txt`) |
| Design and theory | `experiments/LEBRE-V0.55-DESIGN-NOTE-01/` (design note with addenda 01–07, formal note F1 and its erratum 01) | `python experiments/LEBRE-V0.55-DESIGN-NOTE-01/check_inequalities.py` (numerical check of the inequalities) |
| Development and confirmation (plans committed before each run) | LEBRE Lab: `analises/D1_V055_*` to `D4_V055_*`, `BANCO_V055_PLANO.md`, `banco_v055.py` | `*_RESULTADO.md`; `d1_v055/` to `d4_v055/`, `banco_v055_D5/`, `banco_v055_C1/` (`resumo.json`) |
| Real validation (CAMELS-BR positions 170–189, BDG2 145–174) | `experiments/LEBRE-V0.55-DATA-01/`, `experiments/LEBRE-V0.55-VAL-01/` (`val_run.py`, `val_analise.py`) | `VAL_RESULTADO.md`, `VAL_RESULTADO.json` |
| Final-evaluation reserve (rules committed before any download) | `experiments/LEBRE-V0.55-DATA-02/` (`SPLIT_RULES.md`, `snapshot_v055.py`, `make_split_v055.py`) | `SPLIT_V055.json` (+ SHA-256), `SNAPSHOT_SHA256SUMS.txt` (37 raw files, out of git) |
| Final run (single, pre-registered, with placebo inputs) and analysis | `experiments/LEBRE-V0.55-FINAL-01/` (`final_run.py`, `final_analise.py`) | `preds/` (out of git), `FINAL_RESULTADO.md`, `FINAL_RESULTADO.json` |
| External comparison (reference only; plan committed before running) | `experiments/LEBRE-V0.55-COMP-01/` (`comp_run.py`, `comp_fundacao.py`, `ttm_gpu.py`, `comp_analise.py`) | `preds/`, `fundacao/` (out of git), `COMP_RESULTADO.md`, `COMP_RESULTADO.json`, `COMP_MEDIANAS_1000PTS.json` |
| Integrity | `docs/architecture/LEBRE_v0.55_SHA256SUMS.txt` (64 files), `LEBRE_v0.55_SPEC_SHA256SUMS.txt` (specification) | `python scripts/verify_integrity.py` |

**Caveats.** The reserve is consumed: re-running reproduces the published result, but it is not a new evaluation. The foundation models of the comparison ran on a GPU (CUDA build of torch 2.11.0); a partial CPU run was discarded unanalysed (`experiments/LEBRE-V0.55-COMP-01/RUN_NOTAS.md`). GPU kernels are not guaranteed bit for bit across hardware, so their numbers may differ in the last digits. The dense NLMS ARX diverges on some series and is reported with per-series medians.

### What the offline v0.55 smoke check covers

Run `python scripts/reproduce_smoke_v055.py` with NumPy 2.2.5 (the CI version).
It checks regression behavior on committed synthetic fixtures. It does not
load external data, reproduce the 84-series result, or independently validate
statistical claims. The historical `scripts/reproduce_smoke.py` is for
v0.52-r1 and can skip stages that lack artifacts.

### Historical v0.55 final evaluation, in an isolated checkout

This is a replay on the **already consumed v0.55** data, not a new validation.
The current branch does not ship the raw snapshots or per-step prediction
files. Use the original snapshot bytes. A fresh download is usable only if
it passes the frozen hashes; providers can revise historical files. Never
update a published hash to accept a different snapshot. See the snapshot
and loader paths above; data not used in this evaluation are not needed by
the input verifier.

From a checkout of this guide, with full history (fetch before starting if
necessary), activate an environment with CPython 3.11, NumPy 2.2.5 and
pandas 2.2.3. Windows is the reference platform. Use Git Bash or another
Bash shell for this example:

```bash
set -euo pipefail
work="$(mktemp -d)"
git worktree add --detach "$work/replay" HEAD
git worktree add --detach "$work/proto" b0522a062a7fd61bfdaff25827b213922916c4d4
# Copy the original data/external_v052, external_v053, external_v054 and
# external_v055 snapshots to their matching paths under "$work/replay/data".
python scripts/verify_replay_v055.py inputs "$work/replay"

stage="$work/replay/experiments/LEBRE-V0.55-FINAL-01"
export LEBRE055_PROTO="$work/proto/experiments/LEBRE-V0.55-PROTO-01"
test ! -e "$stage/preds"
python "$stage/final_run.py" | tee "$work/run.log"
# A worker failure is logged, not necessarily returned as the process exit status.
if grep -q 'ERRO' "$work/run.log"; then
  echo 'Replay worker failed; inspect run.log.' >&2
  exit 1
fi
test "$(find "$stage/preds" -maxdepth 1 -name '*.json' | wc -l)" -eq 84
test "$(find "$stage/preds" -maxdepth 1 -name '*.npz' | wc -l)" -eq 84
# Remove only the copied summary so a stale file cannot pass verification.
rm -- "$stage/FINAL_RESULTADO.json"
python "$stage/final_analise.py"
python scripts/verify_replay_v055.py summary "$work/replay"
```

Inspect the replay log and keep worktrees until the results have been
reviewed. The summary verifier compares all 84 per-series and aggregate
records against the tracked result, requires exact discrete results, and
uses relative tolerance 1e-8 and absolute tolerance 1e-10 on floats.
It does not assert that the raw predictions were bit-identical. Any
difference should be investigated; a failed or incomplete replay is not
evidence of equivalence. Do not commit or copy the replay over the frozen
outputs.

## 11. LEBRE v0.56 (experimental, not promoted)

The [experiment index](experiments/INDEX.md#towards-v056-from-25-oct-2026)
records the two pre-registered validations. [C5](experiments/LEBRE-V0.56-VAL-01)
did not meet the hydrology criterion; [D4](experiments/LEBRE-V0.56-VAL-02/VAL2_RESULTADO.md)
met it but failed in buildings. The final evaluation was not run. Its
reserve is not an input to these smoke checks or to experimental
development. Use synthetic or previously consumed development inputs for
regressions; preregister any future validation on new series before seeing
its outcomes.

The [D4-G prototype](experiments/LEBRE-V0.56-PROTO-03/) adds a causal scale
reset and output guard. CI exercises synthetic restart regressions only;
this is not a new validation or grounds for promotion.
