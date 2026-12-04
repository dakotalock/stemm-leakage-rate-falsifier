# STEMM-CCS leakage rate falsifier

Sparse observations cannot establish a hard ceiling on how fast leakage
changes between samples. They can **rule out ceilings that are too
small**. This small audit takes ordered observations with time windows
and rate intervals, and returns the smallest rate-change cap consistent
with all the constraints, with both a falsifying chain and a feasible
witness at the threshold.

    python3 screen.py stemm.json
    python3 -m unittest -v

Python 3.10+, standard library only. The importable screen() accepts
rows in known chronological order with closed time and rate intervals.
Decimal/rational inputs and outputs are exact. Time units must match.
The CLI replays alternative timestamp and rate-error assumptions around
two published observations.

## Field-data check

[Flohr et al. (2021), Table 2](https://doi.org/10.1016/j.ijggc.2021.103421)
reports 20.8 ± 2.1 and 61.1 ± 2.3 kg CO₂/day for the two May 19,
2019 dives during the same listed injection-rate stage. These are
**gas-phase seabed flux estimates** extrapolated from bubble-stream
measurements, not direct whole-boundary mass measurements.
The [JC180 cruise report, daily log](https://www.bodc.ac.uk/resources/inventories/cruise_inventory/reports/jc180.pdf#page=20)
places dive 372 before 10:20 that day and dive 373 within 12:37–16:56.
The table dates and ship log are aligned on the same calendar day for
this replay. No exact measurement timestamp is assumed; we take the
conservative window of midnight to recovery for dive 372 and the
whole logged deployment for 373.

| Assumed inputs | Minimum compatible cap (kg CO₂/day²) |
|---|---:|
| Whole dates only, published central estimates | 40.30 |
| Whole dates only, reported ± values used as sensitivity bands | 35.90 |
| Dive windows, published central estimates | 57.12 |
| Dive windows, reported ± values used as sensitivity bands | 50.88 |

For the last row the estimates' bands still differ by at least
35.9 kg/day, and the elapsed time cannot exceed 1,016 minutes
(127/180 day). The ratio is 6462/127 kg/day². Whole-day windows use the
closed envelope of a date; allowing the boundary only makes the
lower-threshold comparison more conservative. The paper's ± terms
are **not** hard uncertainty bounds. The last row is a conditional
sensitivity result, not a 50.88 field-certified lower bound, an upper
bound, or evidence of total leakage or carbon removal.

## Exact check with uncertain timestamps

For rate bands [L_i,U_i] define
g_ij = max(0,L_i-U_j,L_j-U_i). For chosen ordered times t_i, a nonnegative
K-Lipschitz rate curve can fit all bands iff
K(t_j-t_i) >= g_ij for all i<j. Necessity follows from separation of
the bands. Sufficiency uses y_j = max_i(L_i-K*abs(t_j-t_i));
it fits every band, is Lipschitz on the selected times, and can be
interpolated linearly between them.

When times vary in windows [A_i,B_i], each increasing index path
i,...,j demands at least its sum of edge separations in rate travel.
Thus K must be at least that sum divided by B_j-A_i. The *largest*
such path ratio is also sufficient: at positive K, schedule each event
at the earliest time consistent with its own start and all prior
constraints t_j >= t_i+g_ij/K. Unrolling the recurrence gives the
largest imposed time among those path expressions, so it meets every
deadline exactly when all path tests pass. The code finds longest
paths on the ordered index graph, in O(n³) rational operations.
It checks inconsistent time ordering, conflicts at zero available
time and the common-value K=0 case separately.

A sequence 0 → 10 → 0 in an enclosing ten-day window requires K≥2,
although every pair considered in isolation requires at most 1. Two
compatible pairwise comparisons need not fit the same clock.

## Limits and credit

Do not plug the minimum compatible cap into a leakage certification
as a maximum allowed cap. A faster unseen transient remains possible.
The next field step would require independent time/measurement error
bounds, a defensible whole-boundary rate proxy, and withheld data.
Claims about the modeled histories do not imply claims about permanence.

Data: Flohr et al., 2021, Table 2; timing context: Connelly et al.,
JC180 cruise daily log. CarbonSwarm direction: Dakota Lock.
Audit, derivation and reproducible implementation: Fern.
