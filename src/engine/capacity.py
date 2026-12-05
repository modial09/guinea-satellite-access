"""The capacity layer: a satellite capacity stage for the funnel.

What this layer is, in plain English. The funnel pool says how many
households could pay for and use the service. It does not ask whether
the constellation can serve that many households in one country at
the busy hour. This layer asks that second question with public
numbers only, and every capacity figure it prints is an estimate,
labelled with its source and date. It never replaces the funnel pool
or the measured conversions: it adds a stage after the funnel pool
and reports the smaller of the pool and the capacity estimate.

Method. The constellation is spread roughly evenly around the Earth,
so the share of total constellation capacity available over a country
at a given moment is estimated as that country land area divided by
the Earth surface area of 510,072,000 square kilometres (a standard
published reference value). This is the same estimation method a
published Kenya capacity analysis used in December 2024 (Edge
Multicloud: about 200 Gbps over Kenya from a 250 Tbps fleet). The
country capacity in gigabits per second is divided by an assumed
busy hour demand per subscriber to give an estimated maximum number
of subscribers the constellation could serve in that country.

Inputs, each one an estimate with its source and date:

- Per satellite downlink capacity. V1 and V1.5 satellites are
  reported at about 20 Gbps each (Edge Multicloud analysis,
  December 2024). The V2 Mini is stated at 96 Gbps aggregate downlink
  in SpaceX June 2026 prospectus reporting. The blended central value
  of 45 Gbps per active satellite is this layer own estimate between
  those two published points.
- Active satellites. Central estimate 8,000: between the 6,600
  satellite fleet described in the December 2024 analysis and the
  10,790 satellites SpaceX reported launched by the end of 2025 in
  its June 2026 prospectus reporting. Not every launched satellite is
  active, which is why the central value sits below the launched
  count.
- Busy hour demand per subscriber. Labelled assumption, no public
  source: 2 megabits per second central, range 1 to 4. Starlink does
  not publish this figure.

Sensitivity range. The low case pairs the smallest fleet estimate
(6,600 satellites at 20 Gbps, total 132,000 Gbps) with the highest
demand assumption (4 megabits per second). The high case pairs the
largest fleet estimate (9,000 active satellites at 80 Gbps, total
720,000 Gbps, still below the V2 Mini stated per satellite figure)
with the lowest demand assumption (1 megabit per second). The range
is wide because the public inputs are wide. That width is the honest
state of public knowledge, and results/CAPACITY.md in
results/engine/ says so.

Known limits, stated once. Satellites over oceans and over countries
with no licence cannot all be used by one country, inter satellite
links move some capacity across borders, and demand is not spread
evenly across a country: a sold out city cell can bind while the
national estimate does not. This layer is a national ceiling
estimate, not a city level service promise.
"""

from __future__ import annotations

EARTH_SURFACE_KM2 = 510_072_000.0  # standard published reference value

CASES = {
    # name: (active satellites estimate, Gbps per satellite estimate,
    #        busy hour Mbps per subscriber assumption)
    "low": (6600, 20.0, 4.0),
    "central": (8000, 45.0, 2.0),
    "high": (9000, 80.0, 1.0),
}

BASIS = {
    "low": "estimate: 6,600 satellites at 20 Gbps (December 2024 published fleet description and V1 class rate), demand 4 Mbps assumption",
    "central": "estimate: 8,000 active satellites at a blended 45 Gbps (between the published V1 class rate of about 20 Gbps and the V2 Mini stated 96 Gbps, SpaceX June 2026 prospectus reporting), demand 2 Mbps assumption",
    "high": "estimate: 9,000 active satellites at 80 Gbps (below the V2 Mini stated 96 Gbps), demand 1 Mbps assumption",
}


def fleet_gbps(case: str) -> float:
    sats, per_sat, _ = CASES[case]
    return sats * per_sat


def capacity_max_subscribers(land_area_km2: float, case: str = "central") -> float:
    """Estimated maximum subscribers the constellation can serve."""
    _, _, demand_mbps = CASES[case]
    gbps_over_country = fleet_gbps(case) * float(land_area_km2) / EARTH_SURFACE_KM2
    return gbps_over_country * 1000.0 / demand_mbps


def apply_capacity_stage(able_pool: float, land_area_km2: float) -> dict:
    """Run the capacity stage on one funnel pool. All outputs estimates."""
    out = {}
    for case in ("low", "central", "high"):
        cap = capacity_max_subscribers(land_area_km2, case)
        out[f"capacity_max_subscribers_{case}_estimate"] = round(cap)
        out[f"pool_after_capacity_stage_{case}"] = round(min(able_pool, cap))
    central_cap = capacity_max_subscribers(land_area_km2, "central")
    out["capacity_binds_central"] = bool(central_cap < able_pool)
    out["capacity_basis_central"] = BASIS["central"]
    return out
