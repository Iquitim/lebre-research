# Paired M2 point-output ablation

Full M2 output versus pre-M2 adaptive, same learner and targets. Changes in MAE are relative to adaptive alone; negative favors full M2.

| Equipment | Scored | Adaptive °F MAE | M2 °F MAE | Change | Paired ratio CI | ≥2% & CI <1 |
|---|---:|---:|---:|---:|---|---|
| SZCAV | 20400 | 0.15163 | 0.15156 | -0.049% | 0.9960 / 1.0028 | no |
| MZVAV-2-1 | 19200 | 0.13833 | 0.13771 | -0.447% | 0.9556 / 1.0363 | no |

| Equipment | High disagreement n | Change | M2 changes adaptive n | Active-only change | Day p95 ratio |
|---|---:|---:|---:|---:|---:|
| SZCAV | 1660 | -0.032% | 11223 | -0.070% | 1.0092 |
| MZVAV-2-1 | 465 | +16.138% | 19198 | -0.448% | 1.0698 |

High disagreement is an expert forecast gap ≥0.5 °F before observing the target.
Day bootstrap treats days as blocks, not independent devices. Active-only is descriptive.

| Synthetic scenario | Scored | Stable Δ | +0–119 Δ | +0–119 median seed ratio | +0–119 p95 | High disagreement Δ |
|---|---:|---:|---:|---:|---:|---:|
| sign | 21600 | +0.001% | -0.000% | 1.0000 | 1.0000 | -0.029% |
| loss | 21600 | +0.001% | -0.000% | 1.0000 | 1.0000 | -1.072% |
| arrival | 21600 | -5.184% | -3.088% | 0.9975 | 1.0694 | -0.963% |
| stable_arx | 21600 | +0.001% | -0.000% | 1.0000 | 1.0000 | +0.003% |
| stable_walk | 21600 | -5.184% | -4.661% | 0.9531 | 0.9992 | -44.195% |
| outlier | 21600 | +0.001% | -0.000% | 1.0000 | 1.0000 | +0.003% |

24 fresh seeds per scenario. Non-change cases use an aligned +0–119 window; outlier is not a regime change.
Synthetic ratios pool common absolute errors; seed quantiles are separately paired.
No claim of energy savings, identical intervals or general field performance.

## Decision

No clear across-device accuracy gain. Both measured aggregate effects
were below 0.5% and both paired intervals crossed parity. There were
39,600 common measured predictions across 30 equipment-days. In MZVAV,
the high-disagreement slice (465 minutes) had 16.1% higher error with M2,
but its day-block interval spanned 0.889–1.371, so this is diagnostic
rather than a general penalty. Worst measured daily error ratios were
1.029 (SZCAV) and 1.147 (MZVAV). These are labeled equipment files,
but fault labels were not used in this analysis.

There is a conditional counterexample to declaring M2 redundant. In the
synthetic stable random walk, the emitted output had 4.12% lower overall
MAE and 4.66% lower MAE in the aligned 120-step window, pooled across
seeds. The thresholded high-disagreement stable-walk slice has only
151 points across all 24 runs, so its larger percentage is descriptive.
When predictive signal arrived, pooled error was 3.09% lower in the
first 120 steps, but the typical paired improvement was only 0.25% and
the p95 paired result was 6.94% worse. The mix did not materially help
the simulated sign reversal or loss of signal in that window.

Keep the stable library unchanged. If pursuing simplification or
improvement, first test whether the small-case safeguards can be
preserved while suppressing harmful blends on independent equipment.
This shadow ablation is not evidence of code equivalence or of an
energy, memory or maintenance win from removing M2.

## Reproduce

Python 3.12.16, NumPy 2.3.5, lebre 0.4.2; run from this experiment directory.
Measured data: [LBNL v3 experimental files and inventory](https://doi.org/10.6084/m9.figshare.11752740.v3).
No source data are committed.

```sh
mkdir -p data
for f in 21403020 21403011; do
  curl -fLsS "https://ndownloader.figshare.com/files/$f" -o "data/$f"
done
python -m pip install 'numpy==2.3.5' 'lebre==0.4.2'
OPENBLAS_NUM_THREADS=1 python -m unittest -v test_ablate
OPENBLAS_NUM_THREADS=1 python ablate.py --data data --output replay.json
python report.py replay.json
```

Three new unit tests passed. The frozen shared replay is the sibling
experiment's run.py. Its content and each measured input are hashed in
[summary.json](summary.json). Full generated result SHA-256:
`f646b7fda059561450b947e38d5bc20eab8f402bb40c992c022dd876dad181ee`.
