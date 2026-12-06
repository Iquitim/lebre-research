# Hour-end ingestion note (before scoring)

The first run stopped at ingestion, before fitting models. Timestamp-only audit
of each monthly file showed the hourly ONS schema uses a start-of-next-hour
label for hours ending at 01:00 through 23:00, and **23:59** for the final
hour of each day instead of next-day 00:00. A normal end label is mapped back
one hour; 23:59:00 maps to 23:00 of its own day. Other off-hour labels are
rejected; no gap is compressed. The test grid consists of hour starts.
Names are trimmed before comparison. A duplicate with one valid value and
a null retains the valid value; different valid values conflict and the
hour is missing. No score or cutoff is changed. The 2026 scoring dates and
the common-coverage gate remain as in the protocol.
