==========================================================================================
 SPACE FLIGHT DYNAMICS - GMAT PROJECT
 Station-keeping of Meteosat-12 (MTG-I1) at 0 deg longitude
==========================================================================================
 Author   : Daniele Riccardo (DF5000004)
 Course   : Space Flight Dynamics - Prof. Fasano, Prof. Opromolla - A.Y. 2025/2026
 Software : NASA GMAT R2026a
 Content  : 15 GMAT scripts (one per simulated case) + presentation (.pptx)
==========================================================================================


1. HOW TO RUN
------------------------------------------------------------------------------------------
 - Open GMAT, then File > Open... and select one of the .script files.
 - Press Run. Each script is self-contained and can be run on its own.
 - Report files use relative names: GMAT writes them in its own "output" folder.
 - Short runs (30 days) take a few seconds; 1-year runs with the full force model take
   about a minute; the 10.7-year and 55-year runs take a few minutes.
 - Tip: close the plot windows between two runs (GMAT keeps the previous axis scale).


2. COMMON SETUP (all scripts)
------------------------------------------------------------------------------------------
 Epoch            : 04 Dec 2024 00:00:00.000 UTC (start of operations of Meteosat-12)
 Frame            : EarthTODEq (true equator of the epoch)
 Nominal elements : SMA = 42164.169 km (Kepler III with the sidereal day, 86164 s)
                    ECC = 1e-4, INC = 0.001 deg (almost zero, but not singular)
                    RAAN = 73.30 deg (Greenwich sidereal angle at the epoch -> satellite
                    starts at 0 deg longitude), AOP = 0 deg, TA = 0 deg
 Mass             : 1760 kg dry + 400 kg propellant (ChemicalTank attached, so GMAT
                    decreases the mass at every burn) = 2160 kg
 SRP              : area 25 m^2, Cr = 1.4 (spherical model)
 Propagator       : RungeKutta89, accuracy 1e-11, MaxStep 300 s
                    (2700 s for the 10.7-year and 55-year runs)
 Burns            : ImpulsiveBurn in the local VNB frame, DecrementMass = true,
                    Isp = 290 s (N-S: Element2 = normal, E-W: Element1 = tangential)
 Boxes            : inclination <= 0.1 deg (N-S), longitude within +/-0.5 deg (E-W)


3. SCRIPTS
------------------------------------------------------------------------------------------
 PART 1 - NOMINAL GEO

 01_nominal_GEO.script
    Two-body model (gravity 0x0, no Sun/Moon/SRP), 30 days.
    Expected: ground track = a point at 0,0; longitude +/-0.01 deg (2e),
    latitude +/-0.001 deg (i).

 PART 2 - ORBITAL-ELEMENT ERRORS (two-body model, 30 days)

 02_SMA_error.script
    SMA = 42194.169 km (+30 km) or 42134.169 km (-30 km).
    Expected: linear longitude drift, about -/+11.6 deg in 30 days
    (dlambda/dt = -0.013 deg/day per km of Delta-a); latitude unchanged.

 03_ECC_error.script
    ECC = 0.05.
    Expected: longitude oscillation +/-5.7 deg once per day (2e), no drift,
    closed ground-track segment.

 04_INC_error.script
    INC = 10 deg.
    Expected: latitude +/-10 deg (1/day), longitude +/-0.44 deg (i^2/4, 2/day),
    figure-eight ground track.

 05_coupled_a_i.script
    +/-30 km together with INC = 10 deg.
    Expected: the figure-eight drifts West (Delta-a > 0) or East (Delta-a < 0).

 06_coupled_e_i.script
    ECC = 0.05, INC = 10 deg, AOP = 0 deg.
    Expected: inclined figure-eight (longitude +/-5.7 deg, latitude +/-10 deg),
    so thin that it looks like an oblique segment.

 PART 3 - ERROR SOURCES (1 year)

 07_third_body.script
    Point-mass Earth + Sun + Luna.
    Expected: inclination 0 -> ~0.94 deg in one year, RAAN -> ~90 deg,
    latitude envelope +/-0.94 deg.

 08_SRP.script
    SRP only (2160 kg, 25 m^2, Cr = 1.4).
    Expected: eccentricity 1e-4 -> ~4.6e-4 after ~6 months, back after one year;
    longitude band up to +/-0.05 deg; slow drift ~+0.13 deg/yr.

 09_J22.script
    JGM-2 gravity field, degree 2 / order 2 (J2 + J22) only.
    Expected: eastward, accelerating longitude drift, ~90 deg in one year
    (0 deg is close to an unstable point; stable points ~75E and ~105W).

 10_full_model.script
    JGM-2 2x2 + Sun + Luna + SRP.
    Expected: all signatures together (inclination growth, eastward drift,
    one-year eccentricity cycle).

 PART 4 - NORTH-SOUTH STATION-KEEPING (full model, 1 year)

 11_NS_strategy1.script
    Strategy 1 (nullify i). Loop: While -> Propagate to EarthTODEq.Z = 0 (node)
    -> If EarthTODEq.INC > 0.1 -> Target: Vary BurnNS.Element2,
    Achieve EarthTODEq.INC = 0.0001 (tol 1e-5).
    Expected: sawtooth 0 -> 0.1 deg; 9 maneuvers in 343 days, 5.37-5.47 m/s each,
    ~50 m/s per year.

 12_NS_strategy2.script
    Strategy 2 (node inversion). Propagate to EarthTODEq.X = 0 (right ascension
    90/270 deg); variable iy = INC*sin(RAAN); Achieve iy = -0.07 (tol 1e-4),
    i.e. node at 270 deg with i = 0.07 deg.
    Expected: V-shaped inclination, RAAN jumping 90 <-> 270 deg; 6 maneuvers of
    8.7-9.1 m/s; 54.2 m/s at day 363 (last maneuver already pays ~0.07 deg of
    future drift); same cost per year as strategy 1 (~50 m/s).

 PART 5 - EAST-WEST STATION-KEEPING (full model, 1 year)

 13_EW.script
    Longitude box +/-0.5 deg; tangential burns (BurnEW.Element1).
    East edge : If Longitude > 0.5 & SMA < 42167.5 -> Achieve SMA = 42169.169 km
                (about 2.9 km above the synchronous value with J2, ~42166.3 km)
    West edge : If Longitude < -0.5 & SMA > 42166.5 -> Achieve SMA = 42165.3 km
                (small brake only)
    Expected: parabolic longitude arcs, ~0.2 m/s per maneuver, cycles of
    80-115 days, ~1.2 m/s per year.

 PART 6 - COMBINED CONTROL

 14_combined_10.7yr.script
    N-S (strategy 1) + E-W in a single loop, full model, 3908 days (10.7 years),
    MaxStep 2700 s. (For the 1-year check, set the While condition to 365 days.)
    Expected: box kept for the whole run; N-S 497 m/s + E-W 14 m/s = 511 m/s;
    355 kg of propellant used, ~45 kg left in the tank.

 PART 7 - END OF LIFE

 15_EOL_55yr.script
    No maneuvers; J2 + Sun + Luna, SRP off; ~20075 days (55 years).
    Expected: inclination up to ~15 deg after ~27 years, back to ~0 after
    ~53 years; RAAN from 90 deg to 0 deg (maximum of i), then toward 270 deg.


4. NOTES
------------------------------------------------------------------------------------------
 - Mass and SRP area are estimates from public data (3760 kg at launch, ~2 t of
   propellant, ~400 kg reserved for station-keeping).
 - The results listed above are the values shown in the presentation.
 - Theory checks used in the presentation: Delta-V per N-S maneuver = V*delta_i,
   total N-S cost = V*k*LT (k ~ 0.9 deg/yr), rocket equation for the propellant.
==========================================================================================
