# What earns its place in LEBRE v0.55?

Each column compares a layer to the immediately previous forecast. Negative is lower MAE. Brackets are paired 95% ratio intervals; p95 refers to paired block/seed ratios, not point-wise errors. ✓ clear contribution and ! clear harm use the preregistered 2% threshold.

## Reused measured streams

| Stream / window | n | Blocks | Ref → time core | + valid inputs | + M1 | + M2 |
|---|---:|---:|---|---|---|---|
| SZCAV | 20400 | 15 | -30.64% ✓ [0.600–0.835]; p95 0.970 | -2.28% ✓ [0.957–0.994]; p95 1.035 | -1.29% [0.961–1.006]; p95 1.159 | -0.05% [0.996–1.003]; p95 1.009 |
| MZVAV-2-1 | 19200 | 15 | -0.13% [0.893–1.083]; p95 1.135 | -1.20% [0.976–0.999]; p95 1.018 | +0.00% [1.000–1.000]; p95 1.000 | -0.45% [0.957–1.038]; p95 1.070 |
| SZVAV | 14939 | 11 | -49.50% ✓ [0.440–0.680]; p95 0.859 | -4.83% ✓ [0.878–0.995]; p95 1.024 | -2.37% [0.895–1.025]; p95 1.101 | -1.37% [0.957–1.000]; p95 1.000 |
| ONS Itutinga | 8010 | 48 | +18.66% ! [1.030–1.333]; p95 1.835 | -8.30% ✓ [0.841–0.987]; p95 1.329 | -7.63% ✓ [0.855–0.995]; p95 1.252 | -0.00% [1.000–1.000]; p95 1.000 |

| Stream | Persistence MAE | Time only | Core + covariates | Core + M1 | Full M2 |
|---|---:|---:|---:|---:|---:|
| SZCAV | 0.22663 | 0.15720 | 0.15362 | 0.15163 | 0.15156 |
| MZVAV-2-1 | 0.14021 | 0.14002 | 0.13833 | 0.13833 | 0.13771 |
| SZVAV | 0.12088 | 0.06104 | 0.05809 | 0.05671 | 0.05594 |
| ONS Itutinga | 1.89813 | 2.25236 | 2.06544 | 1.90785 | 1.90785 |

AHU errors in °F; ONS errors in m³/s. Days/blocks are dependent within devices.

## Fresh synthetic seeds, known generator families

| Stream / window | n | Blocks | Ref → time core | + valid inputs | + M1 | + M2 |
|---|---:|---:|---|---|---|---|
| sign: all | 21600 | 24 | -13.71% ✓ [0.857–0.869]; p95 0.884 | -28.58% ✓ [0.650–0.780]; p95 1.005 | -3.35% ✓ [0.956–0.978]; p95 1.007 | -0.01% [1.000–1.000]; p95 1.000 |
| sign: stable | 7200 | 24 | -13.40% ✓ [0.857–0.875]; p95 0.896 | -27.75% ✓ [0.658–0.791]; p95 1.007 | -38.36% ✓ [0.563–0.679]; p95 0.811 | -0.03% [0.999–1.000]; p95 1.000 |
| sign: transition | 2880 | 24 | -13.54% ✓ [0.846–0.885]; p95 0.952 | +18.54% ! [1.141–1.227]; p95 1.278 | +37.57% ! [1.304–1.454]; p95 1.796 | -0.00% [1.000–1.000]; p95 1.000 |
| sign: late | 11520 | 24 | -13.94% ✓ [0.854–0.868]; p95 0.895 | -41.10% ✓ [0.499–0.683]; p95 1.006 | +2.52% ! [1.008–1.044]; p95 1.112 | -0.00% [1.000–1.000]; p95 1.000 |
| loss: all | 21600 | 24 | -4.79% ✓ [0.944–0.960]; p95 0.992 | -8.14% ✓ [0.895–0.942]; p95 1.015 | +6.91% ! [1.051–1.087]; p95 1.137 | -0.24% [0.993–1.000]; p95 1.000 |
| loss: stable | 7200 | 24 | -13.40% ✓ [0.857–0.875]; p95 0.896 | -27.75% ✓ [0.658–0.791]; p95 1.007 | -38.36% ✓ [0.563–0.679]; p95 0.811 | -0.03% [0.999–1.000]; p95 1.000 |
| loss: transition | 2880 | 24 | +28.78% ! [1.242–1.339]; p95 1.521 | +57.22% ! [1.443–1.698]; p95 1.921 | +46.95% ! [1.372–1.579]; p95 2.081 | -0.00% [1.000–1.000]; p95 1.000 |
| loss: late | 11520 | 24 | +3.39% ! [1.024–1.045]; p95 1.097 | +3.15% ! [1.020–1.044]; p95 1.085 | +38.99% ! [1.301–1.488]; p95 1.801 | -0.46% [0.987–1.000]; p95 1.000 |
| arrival: all | 21600 | 24 | -6.57% ✓ [0.909–0.964]; p95 1.096 | -6.66% ✓ [0.902–0.966]; p95 1.052 | -10.10% ✓ [0.853–0.943]; p95 1.021 | +0.23% [0.993–1.012]; p95 1.022 |
| arrival: stable | 7200 | 24 | +5.01% ! [1.032–1.077]; p95 1.082 | +0.46% [1.001–1.008]; p95 1.017 | -0.07% [0.998–1.000]; p95 1.000 | -5.13% ✓ [0.925–0.965]; p95 0.988 |
| arrival: transition | 2880 | 24 | +8.93% [0.967–1.250]; p95 1.887 | +4.92% ! [1.024–1.077]; p95 1.114 | -11.71% ✓ [0.783–0.979]; p95 1.000 | -2.60% [0.934–1.011]; p95 1.055 |
| arrival: late | 11520 | 24 | -12.87% ✓ [0.860–0.883]; p95 0.903 | -12.11% ✓ [0.837–0.924]; p95 1.029 | -12.22% ✓ [0.831–0.927]; p95 1.035 | +3.00% ! [1.011–1.056]; p95 1.084 |
| stable_arx: all | 21600 | 24 | -13.72% ✓ [0.857–0.869]; p95 0.885 | -48.89% ✓ [0.481–0.542]; p95 0.638 | -18.65% ✓ [0.765–0.865]; p95 0.956 | -0.01% [1.000–1.000]; p95 1.000 |
| stable_arx: stable | 7200 | 24 | -13.40% ✓ [0.857–0.875]; p95 0.896 | -27.75% ✓ [0.658–0.791]; p95 1.007 | -38.36% ✓ [0.563–0.679]; p95 0.811 | -0.03% [0.999–1.000]; p95 1.000 |
| stable_arx: transition | 2880 | 24 | -13.34% ✓ [0.853–0.880]; p95 0.923 | -51.66% ✓ [0.423–0.550]; p95 0.802 | -15.75% ✓ [0.731–0.973]; p95 1.103 | -0.00% [1.000–1.000]; p95 1.000 |
| stable_arx: late | 11520 | 24 | -14.01% ✓ [0.853–0.868]; p95 0.894 | -61.39% ✓ [0.379–0.394]; p95 0.430 | +3.46% ! [1.025–1.044]; p95 1.073 | -0.00% [1.000–1.000]; p95 1.000 |
| stable_walk: all | 21600 | 24 | +3.59% ! [1.027–1.048]; p95 1.069 | +0.48% [1.003–1.006]; p95 1.011 | -0.02% [1.000–1.000]; p95 1.000 | -3.91% ✓ [0.950–0.970]; p95 0.983 |
| stable_walk: stable | 7200 | 24 | +5.01% ! [1.032–1.077]; p95 1.082 | +0.46% [1.001–1.008]; p95 1.017 | -0.07% [0.998–1.000]; p95 1.000 | -5.13% ✓ [0.925–0.965]; p95 0.988 |
| stable_walk: transition | 2880 | 24 | +4.04% ! [1.029–1.052]; p95 1.099 | +0.17% [0.998–1.005]; p95 1.015 | +0.06% [1.000–1.002]; p95 1.000 | -4.10% ✓ [0.947–0.972]; p95 1.007 |
| stable_walk: late | 11520 | 24 | +2.61% ! [1.019–1.034]; p95 1.056 | +0.58% [1.004–1.008]; p95 1.015 | -0.00% [1.000–1.000]; p95 1.000 | -3.10% ✓ [0.962–0.976]; p95 0.992 |
| outlier: all | 21600 | 24 | -13.82% ✓ [0.856–0.868]; p95 0.886 | -48.01% ✓ [0.489–0.553]; p95 0.649 | -18.97% ✓ [0.760–0.863]; p95 0.952 | -0.01% [1.000–1.000]; p95 1.000 |
| outlier: stable | 7200 | 24 | -13.40% ✓ [0.857–0.875]; p95 0.896 | -27.75% ✓ [0.658–0.791]; p95 1.007 | -38.36% ✓ [0.563–0.679]; p95 0.811 | -0.03% [0.999–1.000]; p95 1.000 |
| outlier: transition | 2880 | 24 | -14.14% ✓ [0.843–0.875]; p95 0.921 | -46.12% ✓ [0.471–0.615]; p95 0.856 | -17.02% ✓ [0.727–0.952]; p95 1.097 | -0.00% [1.000–1.000]; p95 1.000 |
| outlier: late | 11520 | 24 | -14.00% ✓ [0.853–0.868]; p95 0.894 | -61.16% ✓ [0.381–0.397]; p95 0.437 | +2.83% ! [1.013–1.040]; p95 1.073 | -0.00% [1.000–1.000]; p95 1.000 |

For stationary and outlier controls, transition is a clock-aligned window.

## Analytic operations per step

| Stream | Core without covariates | Core with covariates | Full |
|---|---:|---:|---:|
| SZCAV | 370.1 | 351.5 | 725.5 |
| MZVAV-2-1 | 343.1 | 347.3 | 658.4 |
| SZVAV | 336.0 | 411.2 | 763.1 |
| ONS Itutinga | 333.6 | 382.4 | 674.3 |
| sign | 291.9 | 401.0 | 779.2 |
| loss | 286.1 | 412.2 | 784.7 |
| arrival | 245.7 | 336.3 | 708.8 |
| stable_arx | 291.6 | 402.7 | 780.9 |
| stable_walk | 244.8 | 249.8 | 621.3 |
| outlier | 291.6 | 404.8 | 783.0 |

Package operation-count model only, not wall time or measured energy. Reading a shadow M1 output does not disable the final layer and does not measure independent M1-only execution cost.

## What each layer earns in this diagnostic

- **Persistence remains a necessary reference.** It beats the whole ladder
  at Itutinga (1.898 versus 1.908 m³/s MAE for the full model), and the
  temporal core alone hurts the synthetic stable random walk. Do not
  treat persistence as an inferior straw man.
- **The core has the strongest measured case for retention.** Own-history
  forecasting helps clearly on SZCAV and SZVAV, and enabling covariates
  adds further gains. The measured MZVAV effect is smaller. In Itutinga,
  enabling covariates helps relative to the weaker time-only core, not
  relative to persistence. The comparison does not assert physical causes.
- **M1 adds precision, but can carry the old relationship into a new
  regime.** Its error fell 38.36% relative to core before the synthetic
  sign reversal and rose 37.57% in the first 120 steps afterward. After
  simulated signal loss the early increase was 46.95%. M1 also gave a
  7.63% reduction at Itutinga relative to the covariate core. Not a blanket
  recommendation to remove M1; the trade-off identifies a precise
  condition to stress in independent data.
- **M2's clearest benefit here is protection when persistence is strong.**
  It recovered 3.91% relative to adaptive in the synthetic stable random
  walk, not a claim of superiority over persistence (full was about
  0.003% worse than persistence in pooled results). No measured stream
  had a clear incremental M2 gain by the precommitted threshold;
  it barely changed the abrupt synthetic reversal/loss outputs and
  worsened the late signal-arrival window by 3.00%.
- **Keep 0.4.2/v0.55 intact.** The measured full path counted roughly 1.8
  to 2.1 times the operation model's cost of the covariate core
  (including the entire replay and warmup, not a hardware measurement).
  That extra cost should be justified by target workload, not by an
  architecture-wide promise. A future experiment should first test
  whether M1's benefit during stability can be preserved when a previously
  useful relationship breaks, without accelerating forgetting globally or
  making hard switches. Seek independently documented event windows and
  keep persistence as a mandatory baseline.

Across reused measured streams there were 62,549 paired forecasts,
and across the 144 synthetic runs 129,600 scored forecasts. None of
these diagnostics alone authorizes simplification or publication.

## Reproduce

Python 3.12.16, NumPy 2.3.5, PyArrow 21.0.0, lebre 0.4.2. Use the code in this
branch and its sibling experiments. This study repurposes known data, not an
unseen hardware validation. Raw input data are not committed.

```sh
mkdir -p hvac_data ons_data
for f in 21403020 21403011 21403023; do
  curl -fLsS "https://ndownloader.figshare.com/files/$f" -o "hvac_data/$f"
done
for y in 2024 2025 2026; do
  for m in $(seq -w 1 12); do
    [ "$y-$m" = "2026-12" ] && continue
    f="DADOS_HIDROLOGICOS_HO_${y}_${m}.parquet"
    curl -fLsS "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/dados_hidrologicos_ho/$f" -o "ons_data/$f"
  done
done
python -m pip install 'lebre==0.4.2' 'numpy==2.3.5' 'pyarrow==21.0.0'
OPENBLAS_NUM_THREADS=1 python -m unittest -v test_ladder
OPENBLAS_NUM_THREADS=1 python ladder.py --hvac-data hvac_data --ons-data ons_data --output replay.json
python report.py replay.json
```

One original SZVAV outside-temperature cell contained `#VALUE!`; the first
run stopped at parsing, before any scores were written or inspected. The read step was then
updated to treat this spreadsheet error as missing, without changing row
order or looking at forecast errors. Three local tests passed. The measured
inputs and the full ONS snapshot hash check are documented in the result.
Attribution: [LBNL v3 measured HVAC files](https://doi.org/10.6084/m9.figshare.11752740.v3)
and [ONS hourly hydraulics](https://dados.ons.org.br/dataset/dados_hidrologicos_ho).
