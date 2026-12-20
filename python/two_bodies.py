#two bodies propagation, validation againt Meteosat-12 results in GMAT. Intagrate the two bodies motion equations with DOP853 
#(Runge-Kutta 8(5,3) of Dormand Prince) adn a relative tollerance of 1e-12 and compare the result with: 
    #analytical period T = 2*pi*sqrt(a^3/mu)
    #circular velocity v = sqrt(mu/a)
    #the values already obtained in GMAT for a geostazionaty orbit

import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
#costants
MU = 398600.4418    #earth gravitational parameter , km^3/s^2
A_GEO = 42164.169   #nominal GEO semimajor axis , km

#GMAT reference values
T_GMAT = 86164.0886 #sideral period , s
V_GMAT = 3.075 #orbiatl velocity , km/s

#dynamic
def two_bodies(t, y):
    #vectorial field of two bodies problem
    #y = [x, y, z, vx, vy, vz] -> dy/dt = [vx, vy, vz, ax, ay, az] with a = -mu * r / |r|^3
    r = y[:3]
    v = y[3:]
    r_norm = np.linalg.norm(r)
    a = -MU*r/r_norm**3
    return np.concatenate((v,a))

def energy(y):
    #specific energy: v^2/2-MU/r; has to be costant
    r = np.linalg.norm(y[:3])
    v = np.linalg.norm(y[3:])
    return 0.5*v**2-MU/r

def angular_momentum(y):
    #specific angular momentum h = r x v; has to be costant
    return np.cross(y[:3], y[3:])

def main():
    #initial condition: equatorial circular orbit with GEO radius
    v_circ = np.sqrt(MU/A_GEO)
    y0 = np.array ([A_GEO, 0.0, 0.0, 0.0, v_circ, 0.0])

    T_analytic = 2*np.pi*np.sqrt(A_GEO**3/MU)

    print("=" * 62)
    print("  TWO BODIES PROPAGATION  -  validazione contro GMAT")
    print("=" * 62)
    print(f"  samimajor axis         a = {A_GEO:12.4f} km")
    print(f"  circular velocity      v = {v_circ:12.6f} km/s")
    print(f"  GMAT reference         v = {V_GMAT:12.6f} km/s")
    print(f"  difference                     = {abs(v_circ - V_GMAT)*1000:12.3f} m/s")
    print()
    print(f"  analytic period        T = {T_analytic:12.6f} s")
    print(f"  GMAT reference         T = {T_GMAT:12.6f} s")
    print(f"  difference               = {abs(T_analytic - T_GMAT):12.6f} s")
    print()
    #integration on one complete period
    sol = solve_ivp(
        two_bodies,
        t_span = (0.0, T_analytic),
        y0 = y0,
        method="DOP853",
        rtol=1e-12,
        atol=1e-12,
        dense_output=True,
    )
        #final state: the last column of the solution matrix
    y_final = sol.y[:, -1]

    #1) after one complete period the orbit must close on itself
    err_pos = np.linalg.norm(y_final[:3] - y0[:3])
    err_vel = np.linalg.norm(y_final[3:] - y0[3:])

    print("-" * 62)
    print("  INTEGRATION RESULTS")
    print("-" * 62)
    print(f"  method                        : DOP853, rtol = 1e-12")
    print(f"  accepted steps                : {sol.t.size}")
    print(f"  field evaluations             : {sol.nfev}")
    print()
    print(f"  position error after 1 period = {err_pos*1000:11.6f} m")
    print(f"  velocity error after 1 period = {err_vel*1000:11.6f} m/s")
    #2) energy and angular momentum are first integrals of the two bodies problem
    E0 = energy(y0)
    E1 = energy(y_final)
    drift_E = abs((E1 - E0) / E0)

    h0 = angular_momentum(y0)
    h1 = angular_momentum(y_final)
    drift_h = np.linalg.norm(h1 - h0) / np.linalg.norm(h0)

    print()
    print(f"  specific energy               = {E0:14.9f} km^2/s^2")
    print(f"  relative energy drift         = {drift_E:11.3e}")
    print(f"  relative angular mom. drift   = {drift_h:11.3e}")
    #3) plot: orbit in the equatorial plane and radius deviation
    tt = np.linspace(0.0, T_analytic, 2000)
    xyz = sol.sol(tt)
    rr = np.linalg.norm(xyz[:3], axis=0)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))

    ax[0].plot(xyz[0], xyz[1], lw=1.4)
    ax[0].plot(0, 0, "o", ms=7)
    ax[0].set_aspect("equal")
    ax[0].set_xlabel("x [km]")
    ax[0].set_ylabel("y [km]")
    ax[0].set_title("GEO orbit propagated over one period")
    ax[0].grid(alpha=0.3)

    ax[1].plot(tt/3600.0, (rr - A_GEO)*1000.0, lw=1.2)
    ax[1].set_xlabel("time [h]")
    ax[1].set_ylabel("r - a  [m]")
    ax[1].set_title("Deviation from nominal radius")
    ax[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig("two_bodies_geo.png", dpi=140)
    print()
    print("  plot saved in two_bodies_geo.png")

if __name__ == "__main__":
    main()



