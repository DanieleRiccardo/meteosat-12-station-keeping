# Station-keeping of Meteosat-12 (MTG-I1) at 0° longitude

**Space Flight Dynamics — GMAT project**

| | |
|---|---|
| **Author** | Daniele Riccardo |
| **Course** | Space Flight Dynamics — Prof. Fasano, Prof. Opromolla — A.Y. 2025/2026 |
| **Software** | NASA GMAT R2026a |
| **Content** | 15 GMAT scripts (one per simulated case), two Python scripts and the project presentation |

The study follows Meteosat-12 from its nominal geostationary slot to the end of its
life: first the signature of each injection error, then the perturbations that move
the satellite out of its box, then two North-South control strategies and an
East-West one, their combination over a full 10.7-year mission, and finally the
uncontrolled 55-year evolution.

---

## 1. How to run

- Open GMAT, then **File → Open…** and select one of the `.script` files.
- Press **Run**. Each script is self-contained and can be run on its own.
- Report files use relative names: GMAT writes them in its own `output` folder.
- Short runs (30 days) take a few seconds; 1-year runs with the full force model take
  about a minute; the 10.7-year and 55-year runs take a few minutes.
- Tip: close the plot windows between two runs, GMAT keeps the previous axis scale.

## 2. Common setup

| | |
|---|---|
| **Epoch** | 04 Dec 2024 00:00:00.000 UTC (start of operations of Meteosat-12) |
| **Frame** | `EarthTODEq` — true equator of the epoch |
| **Nominal elements** | SMA = 42164.169 km (Kepler III with the sidereal day, 86164 s) · ECC = 1e-4 · INC = 0.001° (almost zero, but not singular) · RAAN = 73.30° (Greenwich sidereal angle at the epoch, so the satellite starts at 0° longitude) · AOP = 0° · TA = 0° |
| **Mass** | 1760 kg dry + 400 kg propellant = 2160 kg. A `ChemicalTank` is attached, so GMAT decreases the mass at every burn |
| **SRP** | area 25 m², Cr = 1.4, spherical model |
| **Propagator** | RungeKutta89. Accuracy 1e-11, tightened to 1e-12 in the controlled runs 11–14. MaxStep 300 s in the 30-day runs (01–06) and 2700 s from 07 onwards |
| **Burns** | `ImpulsiveBurn` in the local VNB frame, `DecrementMass = true`, Isp = 290 s. N-S uses `Element2` (normal), E-W uses `Element1` (tangential) |
| **Control boxes** | inclination ≤ 0.1° (N-S), longitude within ±0.5° (E-W) |

## 3. Scripts

### Part 1 — Nominal GEO

**[`01_nominal_GEO.script`](01_nominal_GEO.script)**
Two-body model (gravity 0×0, no Sun/Moon/SRP), 30 days.
*Expected:* ground track reduced to a point at (0, 0); longitude ±0.01° (2e),
latitude ±0.001° (i).

### Part 2 — Orbital-element errors
*Two-body model, 30 days.*

**[`02_SMA_error.script`](02_SMA_error.script)**
SMA = 42194.169 km (+30 km), or 42134.169 km (−30 km).
*Expected:* linear longitude drift of about ∓11.6° in 30 days
(dλ/dt = −0.013 °/day per km of Δa); latitude unchanged.

**[`03_ECC_error.script`](03_ECC_error.script)**
ECC = 0.05.
*Expected:* longitude oscillation of ±5.7° once per day (2e), no drift,
closed ground-track segment.

**[`04_INC_error.script`](04_INC_error.script)**
INC = 10°.
*Expected:* latitude ±10° (once per day), longitude ±0.44° (i²/4, twice per day),
figure-eight ground track.

**[`05_coupled_a_i.script`](05_coupled_a_i.script)**
±30 km together with INC = 10°.
*Expected:* the figure-eight drifts West (Δa > 0) or East (Δa < 0).

**[`06_coupled_e_i.script`](06_coupled_e_i.script)**
ECC = 0.05, INC = 10°, AOP = 0°.
*Expected:* inclined figure-eight (longitude ±5.7°, latitude ±10°), so thin that it
looks like an oblique segment.

### Part 3 — Error sources
*One year.*

**[`07_third_body.script`](07_third_body.script)**
Point-mass Earth + Sun + Luna.
*Expected:* inclination from 0 to about 0.94° in one year, RAAN towards 90°,
latitude envelope ±0.94°.

**[`08_SRP.script`](08_SRP.script)**
Solar radiation pressure only (2160 kg, 25 m², Cr = 1.4).
*Expected:* eccentricity from 1e-4 to about 4.6e-4 after roughly six months, back
after one year; longitude band up to ±0.05°; slow drift of about +0.13 °/yr.

**[`09_J22.script`](09_J22.script)**
JGM-2 gravity field, degree 2 / order 2 (J2 + J22) only.
*Expected:* eastward, accelerating longitude drift, about 90° in one year. 0° is
close to an unstable point; the stable points sit near 75°E and 105°W.

**[`10_full_model.script`](10_full_model.script)**
JGM-2 2×2 + Sun + Luna + SRP.
*Expected:* all the signatures together — inclination growth, eastward drift,
one-year eccentricity cycle.

### Part 4 — North-South station-keeping
*Full model, one year.*

**[`11_NS_strategy1.script`](11_NS_strategy1.script)** — nullify the inclination
Loop: `While` → `Propagate` to `EarthTODEq.Z = 0` (node) → `If EarthTODEq.INC > 0.1`
→ `Target`: vary `Burn_NS.Element2`, achieve `EarthTODEq.INC = 0.0001` (tol 1e-5).
*Expected:* sawtooth between 0 and 0.1°; **9 manoeuvres in 343 days**, 5.37–5.47 m/s
each, about 50 m/s per year.

**[`12_NS_strategy2.script`](12_NS_strategy2.script)** — node inversion
`Propagate` to `EarthTODEq.X = 0` (right ascension 90°/270°); variable
`iy = INC·sin(RAAN)`; achieve `iy = −0.07` (tol 1e-4), that is the node at 270° with
i = 0.07°.
*Expected:* V-shaped inclination, RAAN jumping between 90° and 270°; 6 manoeuvres of
8.7–9.1 m/s; 54.2 m/s at day 363, the last manoeuvre already paying for about 0.07°
of future drift. Same cost per year as strategy 1, about 50 m/s.

### Part 5 — East-West station-keeping
*Full model, one year.*

**[`13_EW.script`](13_EW.script)**
Longitude box ±0.5°, tangential burns on `BurnEW.Element1`.

| Edge | Condition | Target |
|---|---|---|
| East | longitude > 0.5° and SMA < 42167.5 km | SMA = 42169.169 km, about 2.9 km above the synchronous value with J2 (≈42166.3 km) |
| West | longitude < −0.5° and SMA > 42166.5 km | SMA = 42165.3 km, a small brake only |

*Expected:* parabolic longitude arcs, about 0.2 m/s per manoeuvre, cycles of
80–115 days, about 1.2 m/s per year.

### Part 6 — Combined control

**[`14_combined_10.7yr.script`](14_combined_10.7yr.script)**
N-S strategy 1 and E-W in a single loop, full model, 3908 days (10.7 years),
MaxStep 2700 s. For a one-year check, set the `While` condition to 365 days.
*Expected:* the box is held for the whole run; N-S 497 m/s + E-W 14 m/s = 511 m/s;
355 kg of propellant used, about 45 kg left in the tank.

### Part 7 — End of life

**[`15_EOL_55yr.script`](15_EOL_55yr.script)**
No manoeuvres; JGM-2 2×2 + Sun + Luna, SRP off; about 20075 days (55 years).
*Expected:* inclination rising to about 15° after some 27 years and back to about 0°
after some 53 years; RAAN from 90° to 0° at the maximum of i, then towards 270°.

## 4. Python

The study is being rewritten in Python, one force at a time.

**[`python/two_bodies.py`](python/two_bodies.py)**
Two-body motion on the nominal GEO orbit over one period, integrated with DOP853
(relative tolerance 1e-12).
*Result:* the orbit closes to 0.09 mm; energy and angular momentum are conserved to
about 2e-14.

**[`python/j2_propagation.py`](python/j2_propagation.py)**
Adds J2 and measures the drift of the ascending node on a circular orbit at
a = 7000 km and i = 51.6°, over 3 days.
*Result:* −4.487 °/day against −4.469 °/day from the first-order analytical formula, a
0.4% difference. It stays the same when the tolerance goes from 1e-9 to 1e-12, so it
does not come from the integrator.

Next steps: Sun, Moon and impulsive manoeuvres. The scripts need `numpy`, `scipy` and
`matplotlib`, and run from the `python` folder with `python two_bodies.py` or
`python j2_propagation.py`.

## 5. Notes

- Mass and SRP area are estimates from public data: 3760 kg at launch, about 2 t of
  propellant, about 400 kg reserved for station-keeping.
- The results listed above are the values shown in the presentation.
- Theory checks used in the presentation: ΔV per N-S manoeuvre = V·δi; total N-S cost
  = V·k·LT with k ≈ 0.9 °/yr; rocket equation for the propellant.

---

Presentation: [`SFD_project_presentation.pptx`](SFD_project_presentation.pptx)
