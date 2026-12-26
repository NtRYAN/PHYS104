"""Exact SI physical constants and shared helpers for PHYS 104 (Chapters 22–32)."""
import math

K_E = 8.9875517923e9       # Coulomb constant [N*m^2/C^2]
EPS_0 = 8.8541878128e-12   # Vacuum permittivity [F/m]
MU_0 = 4.0 * math.pi * 1e-7  # Vacuum permeability [H/m]
E_CHARGE = 1.602176634e-19 # Elementary charge [C]
M_E = 9.1093837015e-31     # Electron mass [kg]
M_P = 1.67262192369e-27    # Proton mass [kg]
RHO_CU = 1.68e-8           # Copper resistivity at 20 C [Ohm*m]
ALPHA_CU = 0.00393         # Copper temperature coefficient [1/K]
N_CU = 8.49e28             # Free electron density in copper [1/m^3]

def r4(x):
    return round(float(x), 4)

def r5(x):
    return round(float(x), 5)

def clamp(x, lo, hi):
    return lo if x < lo else (hi if x > hi else x)
