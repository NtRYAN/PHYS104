"""PHYS 104 Chapters 26–29: Currents, DC MNA Circuits, and Magnetic Fields (SI Units -> JSON)."""
import math
import numpy as np
from scipy.integrate import solve_ivp
from .constants import E_CHARGE, M_E, MU_0, RHO_CU, ALPHA_CU, N_CU, r4, clamp


# ---------------------------------------------------------------------------
# Chapter 26: Current & Resistance (Electron Drift, Lattice Collisions, Joule Heating)
# ---------------------------------------------------------------------------
def simulate_ch26(fps=30, duration=4.0, length_m=0.50, radius_mm=0.6):
    n_frames = int(fps * duration)
    area = math.pi * (radius_mm * 1e-3) ** 2
    R0 = RHO_CU * length_m / area

    # Deterministic 24 electrons drifting through crystal lattice
    rng = np.random.default_rng(26)
    n_elec = 24
    ex = rng.uniform(-0.45, 0.45, n_elec)
    ey = rng.uniform(-0.10, 0.10, n_elec)
    ez = rng.uniform(-0.10, 0.10, n_elec)

    temp_C = 25.0
    dt = 1.0 / fps
    frames = []
    for idx in range(n_frames):
        t = idx / fps
        # Voltage ramps smoothly from 0.2 V to 3.5 V -> current climbs -> Joule heating glows!
        V = 0.2 + 3.3 * (0.5 - 0.5 * math.cos(math.pi * min(1.0, t / (duration * 0.85))))
        R = R0 * (1.0 + ALPHA_CU * (temp_C - 20.0))
        I = V / R
        P = I * V
        v_d_mm_s = (I / (N_CU * E_CHARGE * area)) * 1e3
        # Simplified lumped thermal rise for visual Joule glow
        temp_C += dt * (P * 1.4 - (temp_C - 25.0) * 0.35)
        heat_glow = clamp((temp_C - 35.0) / 360.0, 0.0, 1.0)

        # Advance electrons opposite to conventional current (+x current -> -x electron drift)
        drift_step = 0.008 + 0.045 * clamp(I / 180.0, 0.0, 1.2)
        ex -= drift_step
        ex = np.where(ex < -0.46, ex + 0.92, ex)
        # Thermal lattice scattering jitter increases with temperature
        jitter = 0.005 + 0.018 * heat_glow
        ey = np.clip(ey + rng.normal(0, jitter, n_elec), -0.11, 0.11)
        ez = np.clip(ez + rng.normal(0, jitter, n_elec), -0.11, 0.11)

        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "V_volts": r4(V),
            "I_amps": r4(I),
            "R_mOhm": r4(R * 1e3),
            "P_watts": r4(P),
            "v_drift_mm_s": r4(v_d_mm_s),
            "temp_C": r4(temp_C),
            "heat_glow": r4(heat_glow),
            "electrons": [[r4(ex[k]), r4(ey[k]), r4(ez[k])] for k in range(n_elec)],
        })

    return {
        "chapter": 26,
        "title_en": "Current & Resistance",
        "title_ar": "التيار والمقاومة",
        "formula": "I = n|q|Av_d · P = I²R",
        "fps": fps,
        "params": {"length_m": length_m, "radius_mm": radius_mm, "R0_mOhm": r4(R0 * 1e3)},
        "telemetry_keys": [
            {"key": "I_amps", "label": "CURR I", "unit": "A"},
            {"key": "P_watts", "label": "JOULE P", "unit": "W"},
            {"key": "temp_C", "label": "TEMP T", "unit": "°C"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 27: DC Circuits (True Modified Nodal Analysis MNA Solver + Breadboard)
# ---------------------------------------------------------------------------
def solve_dc_mna(V_bat=9.0, R1=220.0, R2=330.0, R3=470.0, V_led=2.0):
    """
    Breadboard circuit:
      Node 0 (GND) -> Battery V_bat -> Node 1 (VCC)
      Branch A: Node 1 -> R1 -> Node 2 -> LED1 (Vf=V_led, r_d=15 Ohm) -> GND
      Branch B: Node 1 -> R2 -> Node 3 -> (R3 || LED2) -> GND
    Solved via exact Modified Nodal Analysis (G * V = I) with piecewise-linear LED diode model.
    """
    r_d = 15.0
    # Node 1 is fixed at V_bat; solve 2x2 conductance matrix for [V2, V3]
    g1 = 1.0 / R1
    g2 = 1.0 / R2
    g3 = 1.0 / R3
    # Assume both LEDs forward biased if V_bat > V_led; verify self-consistently
    led1_on = V_bat > V_led
    led2_on = True
    for _ in range(4):
        gd1 = (1.0 / r_d) if led1_on else 0.0
        gd2 = (1.0 / r_d) if led2_on else 0.0
        G = np.array([
            [g1 + gd1, 0.0],
            [0.0, g2 + g3 + gd2],
        ], dtype=float)
        rhs = np.array([
            g1 * V_bat + gd1 * V_led,
            g2 * V_bat + gd2 * V_led,
        ], dtype=float)
        V2, V3 = np.linalg.solve(G, rhs)
        new_l1 = V2 > V_led
        new_l2 = V3 > V_led
        if new_l1 == led1_on and new_l2 == led2_on:
            break
        led1_on, led2_on = new_l1, new_l2

    I_R1 = (V_bat - V2) / R1
    I_R2 = (V_bat - V3) / R2
    I_R3 = V3 / R3
    I_led2 = max(0.0, (V3 - V_led) / r_d) if led2_on else 0.0
    I_total = I_R1 + I_R2
    return {
        "nodes_V": {"GND": 0.0, "VCC": r4(V_bat), "N2_LED1": r4(V2), "N3_SPLIT": r4(V3)},
        "I_total_mA": r4(I_total * 1e3),
        "I_led1_mA": r4(I_R1 * 1e3),
        "I_led2_mA": r4(I_led2 * 1e3),
        "I_R3_mA": r4(I_R3 * 1e3),
        "led1_glow": r4(clamp(I_R1 / 0.030, 0.0, 1.0)),
        "led2_glow": r4(clamp(I_led2 / 0.025, 0.0, 1.0)),
        "P_total_mW": r4(V_bat * I_total * 1e3),
    }


def simulate_ch27(fps=30, duration=4.0, R1=220.0, R2=330.0, R3=470.0):
    n_frames = int(fps * duration)
    # Probe pairs cycle across nodes to demonstrate live multimeter measurements
    probe_schedule = [
        ("VCC", "GND"),
        ("VCC", "N2_LED1"),
        ("N2_LED1", "GND"),
        ("N3_SPLIT", "GND"),
    ]
    frames = []
    for idx in range(n_frames):
        t = idx / fps
        V_bat = 3.0 + 9.0 * (0.5 - 0.5 * math.cos(2.0 * math.pi * t / duration))
        sol = solve_dc_mna(V_bat=V_bat, R1=R1, R2=R2, R3=R3)
        pair = probe_schedule[min(len(probe_schedule) - 1, int(4 * idx / n_frames))]
        dmm_V = sol["nodes_V"][pair[0]] - sol["nodes_V"][pair[1]]
        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "V_bat": r4(V_bat),
            "dmm_V": r4(dmm_V),
            "probe_red": pair[0],
            "probe_black": pair[1],
            **sol,
        })

    return {
        "chapter": 27,
        "title_en": "DC Circuits (MNA)",
        "title_ar": "دوائر التيار المستمر",
        "formula": "Σ I_in = Σ I_out · Σ ΔV = 0",
        "fps": fps,
        "params": {"R1_Ohm": R1, "R2_Ohm": R2, "R3_Ohm": R3},
        "telemetry_keys": [
            {"key": "dmm_V", "label": "DMM V", "unit": "V"},
            {"key": "I_total_mA", "label": "I TOTAL", "unit": "mA"},
            {"key": "P_total_mW", "label": "POWER", "unit": "mW"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 28: Magnetic Fields (Helmholtz Coils & Lorentz Helical Electron Beam)
# ---------------------------------------------------------------------------
def simulate_ch28(fps=30, duration=4.0, B_mT=1.5, v_perp_km_s=2600.0, v_par_km_s=380.0):
    n_frames = int(fps * duration)
    # Solve exact relativistic/classical Lorentz equation dv/dt = (q/m)(v x B) via SciPy RK45!
    q_over_m = -E_CHARGE / M_E  # electron
    B_vec = np.array([0.0, B_mT * 1e-3, 0.0])  # uniform B along +Y (Helmholtz axis)

    r_cyc = (M_E * v_perp_km_s * 1e3) / (E_CHARGE * B_mT * 1e-3)  # exact cyclotron radius [m]
    omega_c = (E_CHARGE * B_mT * 1e-3) / M_E
    T_cyc = 2.0 * math.pi / omega_c  # cyclotron period [s]
    sim_span = 2.8 * T_cyc  # 2.8 full helical turns over 4s visual playback

    def rhs(_, y):
        v = y[3:6]
        a = q_over_m * np.cross(v, B_vec)
        return np.concatenate([v, a])

    y0 = np.array([r_cyc, -0.025, 0.0, 0.0, v_par_km_s * 1e3, v_perp_km_s * 1e3])
    t_eval = np.linspace(0.0, sim_span, n_frames)
    sol = solve_ivp(rhs, (0.0, sim_span), y0, t_eval=t_eval, rtol=1e-9, atol=1e-11)

    # Scale physical meters (~1 cm cyclotron radius) nicely into 3D scene units (~0.24 m)
    vis_scale = 0.22 / max(r_cyc, 1e-5)
    trail = [[r4(sol.y[0, k] * vis_scale), r4(sol.y[1, k] * vis_scale), r4(sol.y[2, k] * vis_scale)] for k in range(n_frames)]

    frames = []
    for idx in range(n_frames):
        v_now = sol.y[3:6, idx]
        F_vec = -E_CHARGE * np.cross(v_now, B_vec)
        frames.append({
            "frame": idx + 1,
            "time_s": r4(idx / fps),
            "sim_ns": r4(t_eval[idx] * 1e9),
            "pos": trail[idx],
            "B_mT": r4(B_mT),
            "radius_cm": r4(r_cyc * 100.0),
            "F_pN": r4(float(np.linalg.norm(F_vec)) * 1e12),
            "pitch_cm": r4(v_par_km_s * 1e3 * T_cyc * 100.0),
        })

    return {
        "chapter": 28,
        "title_en": "Magnetic Fields (Lorentz)",
        "title_ar": "المجالات المغناطيسية",
        "formula": "F = q(v × B) · r = mv⊥/(|q|B)",
        "fps": fps,
        "params": {"B_mT": B_mT, "v_perp_km_s": v_perp_km_s, "v_par_km_s": v_par_km_s, "trail": trail},
        "telemetry_keys": [
            {"key": "B_mT", "label": "FIELD B", "unit": "mT"},
            {"key": "radius_cm", "label": "RADIUS r", "unit": "cm"},
            {"key": "F_pN", "label": "LORENTZ F", "unit": "pN"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 29: Sources of Magnetic Field (Straight Wire + Solenoid + 3D Compasses)
# ---------------------------------------------------------------------------
def simulate_ch29(fps=30, duration=4.0, I_max=10.0, r_probe_cm=5.0, n_turns_per_m=400.0):
    n_frames = int(fps * duration)
    r_m = r_probe_cm * 1e-2
    compass_angles = [k * (2.0 * math.pi / 8.0) for k in range(8)]

    frames = []
    for idx in range(n_frames):
        t = idx / fps
        # Current smoothly reverses -I_max -> +I_max -> flips compass needles per Right-Hand Rule!
        I = I_max * math.sin(2.0 * math.pi * t / duration)
        B_wire_uT = (MU_0 * I / (2.0 * math.pi * r_m)) * 1e6
        B_sol_mT = (MU_0 * n_turns_per_m * I) * 1e3
        # Compass tangent angle flips 180 deg smoothly when I crosses zero (Earth background B_earth = 30 uT)
        B_earth_uT = 30.0
        needles_rad = []
        for th in compass_angles:
            # Wire along +Y -> tangential B_phi = (-sin th, cos th) * sign(I)
            bx = -math.sin(th) * B_wire_uT + B_earth_uT
            bz = math.cos(th) * B_wire_uT
            needles_rad.append(r4(math.atan2(bz, bx)))

        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "I_amps": r4(I),
            "B_wire_uT": r4(B_wire_uT),
            "B_solenoid_mT": r4(B_sol_mT),
            "ring_glow": r4(clamp(abs(I) / I_max, 0.05, 1.0)),
            "needles_rad": needles_rad,
        })

    return {
        "chapter": 29,
        "title_en": "Sources of Magnetic Field",
        "title_ar": "مصادر المجال المغناطيسي",
        "formula": "B = μ₀I/(2πr) · B_sol = μ₀nI",
        "fps": fps,
        "params": {"I_max": I_max, "r_probe_cm": r_probe_cm, "n_turns_per_m": n_turns_per_m},
        "telemetry_keys": [
            {"key": "I_amps", "label": "CURR I", "unit": "A"},
            {"key": "B_wire_uT", "label": "B WIRE", "unit": "µT"},
            {"key": "B_solenoid_mT", "label": "B SOL", "unit": "mT"},
        ],
        "frames": frames,
    }
