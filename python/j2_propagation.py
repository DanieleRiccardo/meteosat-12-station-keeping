#J2 perturbation: Earth oblateness added to the two-body problem.
#The second zonal harmonic is the largest non-spherical term of the geopotential:
#it makes the orbital plane precess and shifts the orbital period.

import numpy as np
from scipy.integrate import solve_ivp
from two_bodies import MU

RE = 6378.137       #equatorial radius, km
J2 = 1.08262668e-3      #second zonal harmonic , dimensionless

def j2_dynamics(t, y):
    r = y[:3]
    v = y[3:]
    r_norm = np.linalg.norm(r)

    a_kepler = -MU*r/r_norm**3

    k = 1.5*J2*MU*RE**2/r_norm**5
    zr2 = (r[2]/r_norm)**2
    a_j2 = -k*np.array([
        r[0]*(1.0 - 5.0*zr2),
        r[1]*(1.0 - 5.0*zr2),
        r[2]*(3.0 - 5.0*zr2),
    ])

    return np.concatenate ((v, a_kepler + a_j2))

def raan(y):
    #right ascension of the ascending node, extracted from the state vector
    h = np.cross(y[:3], y[3:])
    n = np.cross(np.array([0.0, 0.0, 1.0]), h)
    return np.arctan2(n[1], n[0])

def raan_rate_secular(a, i_rad):
    #analytical secular drift of the node under J2, circular orbit
    n_mean = np.sqrt(MU/a**3)
    return -1.5*J2*(RE/a)**2*n_mean*np.cos(i_rad)

def main():
    A = 7000.0                  #semimajor axis , km
    INC = np.radians(51.6)      #inclination , rad
    DAYS = 3.0

    t_end = DAYS*86400.0
    deg_day = np.degrees(1.0)*86400.0
    expected = raan_rate_secular(A, INC)

    v_circ = np.sqrt(MU/A)
    y0 = np.array([A, 0.0, 0.0,
                   0.0, v_circ*np.cos(INC), v_circ*np.sin(INC)])
    h0 = np.cross(y0[:3], y0[3:])

    print("=" * 78)
    print("  J2 NODAL REGRESSION  -  is the residual physics or numerics?")
    print("=" * 78)
    print(f"  a = {A:.1f} km    i = {np.degrees(INC):.1f} deg    span = {DAYS:.0f} days")
    print(f"  analytical secular rate = {expected*deg_day:.6f} deg/day")
    print()
    print("    rtol    steps     dOmega/dt      residual    drift |h|     drift hz")
    print("  " + "-" * 74)

    for rt in [1e-6, 1e-9, 1e-12]:
        sol = solve_ivp(
            j2_dynamics,
            t_span=(0.0, t_end),
            y0=y0,
            method="DOP853",
            rtol=rt,
            atol=rt,
            dense_output=True,
        )
        tt = np.linspace(0.0, t_end, 4000)
        st = sol.sol(tt)
        om = np.unwrap(np.array([raan(st[:, k]) for k in range(tt.size)]))
        slope = np.polyfit(tt, om, 1)[0]

        h1 = np.cross(st[:3, -1], st[3:, -1])
        drift_hz = abs((h1[2] - h0[2])/h0[2])
        drift_h = abs((np.linalg.norm(h1) - np.linalg.norm(h0))/np.linalg.norm(h0))

        print(f"  {rt:7.0e} {sol.t.size:7d}  {slope*deg_day:12.6f}   "
              f"{abs(slope - expected)/abs(expected):10.3e}   "
              f"{drift_h:10.3e}   {drift_hz:10.3e}")

if __name__ == "__main__":
    main()
