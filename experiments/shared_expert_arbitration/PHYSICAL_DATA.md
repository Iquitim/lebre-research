# Physical holdout (metadata-only selection, before scoring)

Figshare v3 inventory, table 3-4: https://doi.org/10.6084/m9.figshare.11752740.v3.
Use the SZVAV.csv measured single-zone variable-air-volume AHU, file 21403023.
Use the longest continuous run, 2017-09-18 00:00 through 2017-09-24 23:58,
unique one-minute timestamps. Keep the original continuity; no stitching.
September 20, 21, 23, 24 are labeled normal; September 18, 19, 22 are
experimentally imposed fault days. For September 22 there is an immediately
preceding healthy day. The inventory specifies days, not exact minute of
physical response, so report first two hours and whole-day error relative to
the **labeled midnight**, not actual detection delay. Healthy-day switches
are a descriptive proxy, not all false. Each day is not an independent unit.

Forecast supply-air temperature; lag the outdoor air temperature, supply
fan status, heating coil and cooling coil control signals by one minute for
all variants; no label, future, or current-minute features. No calendar
season is declared (reference is persistence). Score common valid expert/
target rows after a 300-minute warmup, also by date and by fault/normal days;
no tuning on physical data. Gate promotion requires wider independent units
and event verification. This single equipment run does not establish a general
advantage.

Do not score RTU.csv as a labeled test: the source export shows label 1 in
all 30,240 rows, including days listed as normal. Do not choose or relabel
examples by forecast errors. No private information is needed to access
this public Figshare release.
