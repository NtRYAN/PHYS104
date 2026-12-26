"""PHYS 104 Chapters 30–32: Faraday Induction, RL Back-EMF Arc Flash, and AC RLC Resonance (SI -> JSON)."""
import math
import cmath
import numpy as np
from .constants import MU_0, r4, clamp


# ---------------------------------------------------------------------------
# Chapter 30: Faraday's Law (Oscillating Bar Magnet + Copper Coil + LED + Scope)
# ---------------------------------------------------------------------------
def simulate_ch30(fps=30, duration=4.0, N_turns=250, freq_Hz=0.75, B0_T=0.12, coil_r_m=0.04):
    n_frames = int(fps * duration)
    area = math.pi * coil_r_m ** 2
    sigma = 0.085  # dipole axial decay length [m]
    amp_x = 0.24   # oscillation stroke [m]
    R_load = 120.0

    frames = []
    scope = []
    for idx in range(n_frames):
        t = idx / fps
        omega = 2.0 * math.pi * freq_Hz
        x = amp_x * math.sin(omega * t)
        v = amp_x * omega * math.cos(omega * t)
        # Axial flux Phi(x) = B0 * A / (1 + (x/sigma)^2)^1.5
        denom = 1.0 + (x / sigma) ** 2
        phi = B0_T * area * (denom ** -1.5)
        dphi_dx = B0_T * area * (-3.0 * x / (sigma ** 2)) * (denom ** -2.5)
        dphi_dt = dphi_dx * v
        emf = -N_turns * dphi_dt  # exact Faraday + Lenz sign!
        I_mA = (emf / R_load) * 1e3
        led_glow = clamp((abs(emf) / 3.8) ** 0.85, 0.0, 1.0)

        scope.append([r4(emf), r4(phi * 1e6)])
        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "magnet_x": r4(x),
            "velocity_m_s": r4(v),
            "flux_uWb": r4(phi * 1e6),
            "emf_V": r4(emf),
            "I_mA": r4(I_mA),
            "led_glow": r4(led_glow),
        })

    return {
        "chapter": 30,
        "title_en": "Faraday's Law",
        "title_ar": "قانون فاراداي",
        "formula": "ε = −N dΦ_B / dt",
        "fps": fps,
        "params": {"N_turns": N_turns, "freq_Hz": freq_Hz, "B0_T": B0_T, "coil_r_m": coil_r_m},
        "scope": scope,
        "telemetry_keys": [
            {"key": "emf_V", "label": "EMF ε", "unit": "V"},
            {"key": "flux_uWb", "label": "FLUX Φ", "unit": "µWb"},
            {"key": "I_mA", "label": "I COIL", "unit": "mA"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 31: Inductance (RL Circuit + Mechanical Switch Opening -> Back-EMF Arc Flash!)
# ---------------------------------------------------------------------------
def simulate_ch31(fps=30, duration=4.0, V_src=24.0, R_coil=6.0, L_H=1.2, t_open=1.8):
    # High-resolution Backward Euler sub-stepping to capture the crisp back-EMF voltage spike & plasma arc!
    sub = 200
    dt = 1.0 / (fps * sub)
    n_frames = int(fps * duration)
    I = 0.0
    events = {"switch_open": t_open}
    frames = []
    scope = []

    for idx in range(n_frames):
        V_L_peak = 0.0
        V_arc = 0.0
        arc_intensity = 0.0
        for s in range(sub):
            t = (idx + s / sub) / fps
            sw_closed = t < t_open
            if sw_closed:
                # L dI/dt + R_coil * I = V_src
                I = (I + (dt / L_H) * V_src) / (1.0 + dt * R_coil / L_H)
                V_L = V_src - R_coil * I
                V_arc = 0.0
            else:
                # Switch opens! Gap opens linearly -> ionized plasma arc sustains current until extinguished
                gap_t = t - t_open
                R_gap = 65.0 + 4800.0 * (gap_t ** 1.45)  # rising arc channel resistance as contacts separate
                R_tot = R_coil + R_gap
                I_prev = I
                I = I / (1.0 + dt * R_tot / L_H)
                dI_dt = (I - I_prev) / dt
                V_L = -L_H * dI_dt  # huge positive/negative inductive kick!
                V_arc = abs(I * R_gap)
                if V_arc > 180.0 and "arc_flash" not in events:
                    events["arc_flash"] = r4(t)
            V_L_peak = V_L if abs(V_L) >= abs(V_L_peak) else V_L_peak
            arc_intensity = max(arc_intensity, clamp((V_arc - 60.0) / 420.0, 0.0, 1.0))

        t_f = idx / fps
        U_B = 0.5 * L_H * I ** 2
        sw_angle = 0.0 if t_f < t_open else clamp((t_f - t_open) / 0.35, 0.0, 1.0)
        scope.append([r4(I), r4(clamp(V_L_peak, -900.0, 900.0))])
        frames.append({
            "frame": idx + 1,
            "time_s": r4(t_f),
            "I_amps": r4(I),
            "V_L_volts": r4(V_L_peak),
            "U_B_J": r4(U_B),
            "switch_open_frac": r4(sw_angle),
            "arc_intensity": r4(arc_intensity),
            "tau_ms": r4(1e3 * L_H / R_coil),
        })

    return {
        "chapter": 31,
        "title_en": "Inductance & Back-EMF",
        "title_ar": "الحث الذاتي وقوس الفصل",
        "formula": "ε_L = −L dI/dt · U_B = ½LI²",
        "fps": fps,
        "params": {"V_src": V_src, "R_coil": R_coil, "L_H": L_H, "t_open": t_open},
        "events": events,
        "scope": scope,
        "telemetry_keys": [
            {"key": "I_amps", "label": "CURR I", "unit": "A"},
            {"key": "V_L_volts", "label": "BACK EMF", "unit": "V"},
            {"key": "U_B_J", "label": "ENERGY U_B", "unit": "J"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 32: Alternating Current Circuits (Series RLC Resonance Frequency Sweep & Phasors)
# ---------------------------------------------------------------------------
def simulate_ch32(fps=30, duration=4.0, V_rms=12.0, R_Ohm=25.0, L_mH=100.0, C_uF=100.0):
    n_frames = int(fps * duration)
    L = L_mH * 1e-3
    C = C_uF * 1e-6
    f0 = 1.0 / (2.0 * math.pi * math.sqrt(L * C))  # exact resonance frequency (~50.33 Hz)

    frames = []
    scope = []
    events = {}
    for idx in range(n_frames):
        t = idx / fps
        # Sweep driving frequency smoothly from 0.35*f0 -> 1.85*f0 passing straight through resonance f0!
        f = f0 * (0.35 + 1.50 * (idx / max(1, n_frames - 1)))
        w = 2.0 * math.pi * f
        X_L = w * L
        X_C = 1.0 / (w * C)
        Z = math.sqrt(R_Ohm ** 2 + (X_L - X_C) ** 2)
        phi_rad = math.atan2(X_L - X_C, R_Ohm)
        I_rms = V_rms / Z
        P_avg = I_rms * V_rms * math.cos(phi_rad)
        Q_factor = (2.0 * math.pi * f0 * L) / R_Ohm
        resonance_glow = clamp(I_rms / (V_rms / R_Ohm), 0.0, 1.0)

        if abs(f - f0) < 1.2 and "resonance" not in events:
            events["resonance"] = r4(t)

        # Sample one crisp instantaneous scope wave point (slow-motion phase for visualization)
        phase_vis = 2.0 * math.pi * 2.5 * t
        v_inst = V_rms * math.sqrt(2) * math.sin(phase_vis)
        i_inst = I_rms * math.sqrt(2) * math.sin(phase_vis - phi_rad)
        scope.append([r4(v_inst), r4(i_inst * 25.0)])

        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "freq_Hz": r4(f),
            "f0_Hz": r4(f0),
            "X_L_Ohm": r4(X_L),
            "X_C_Ohm": r4(X_C),
            "Z_Ohm": r4(Z),
            "I_rms_mA": r4(I_rms * 1e3),
            "phase_deg": r4(math.degrees(phi_rad)),
            "P_avg_W": r4(P_avg),
            "Q_factor": r4(Q_factor),
            "resonance_glow": r4(resonance_glow),
            "V_R": r4(I_rms * R_Ohm),
            "V_L": r4(I_rms * X_L),
            "V_C": r4(I_rms * X_C),
        })

    return {
        "chapter": 32,
        "title_en": "AC & RLC Resonance",
        "title_ar": "دوائر التيار المتردد والرنين",
        "formula": "Z = √(R²+(X_L−X_C)²) · f₀ = 1/(2π√LC)",
        "fps": fps,
        "params": {"V_rms": V_rms, "R_Ohm": R_Ohm, "L_mH": L_mH, "C_uF": C_uF, "f0_Hz": r4(f0)},
        "events": events,
        "scope": scope,
        "telemetry_keys": [
            {"key": "freq_Hz", "label": "FREQ f", "unit": "Hz"},
            {"key": "Z_Ohm", "label": "IMPED Z", "unit": "Ω"},
            {"key": "I_rms_mA", "label": "I RMS", "unit": "mA"},
        ],
        "frames": frames,
    }
