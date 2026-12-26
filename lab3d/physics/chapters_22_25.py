"""PHYS 104 Chapters 22–25: Electrostatics Physics Solvers (SI Units -> JSON)."""
import math
import numpy as np
from .constants import K_E, EPS_0, r4, clamp


# ---------------------------------------------------------------------------
# Chapter 22: Electric Field (Point Charges, Field Lines, Vector Sensors)
# ---------------------------------------------------------------------------
def simulate_ch22(fps=30, duration=4.0, q1_nC=4.0, q2_nC=-4.0, sep_m=0.40):
    n_frames = int(fps * duration)
    # 3D ring of sensor probes around the dipole
    sensor_base = []
    for ring_y in (-0.18, 0.0, 0.18):
        for k in range(8):
            ang = 2.0 * math.pi * k / 8.0
            rad = 0.34 if ring_y == 0 else 0.28
            sensor_base.append([rad * math.cos(ang), ring_y, rad * math.sin(ang)])
    sensors = np.array(sensor_base, dtype=float)

    frames = []
    for idx in range(n_frames):
        t = idx / fps
        # Smooth separation breathing around sep_m so field dynamically evolves
        half_d = 0.5 * sep_m * (1.0 + 0.22 * math.sin(2.0 * math.pi * t / duration))
        charges = [
            {"id": "q1", "q_C": q1_nC * 1e-9, "q_nC": q1_nC, "pos": [-half_d, 0.0, 0.0]},
            {"id": "q2", "q_C": q2_nC * 1e-9, "q_nC": q2_nC, "pos": [half_d, 0.0, 0.0]},
        ]

        probe_data = []
        max_E = 0.0
        for p in sensors:
            E = np.zeros(3)
            for c in charges:
                r_vec = p - np.array(c["pos"])
                r2 = float(np.dot(r_vec, r_vec)) + 1e-4
                r = math.sqrt(r2)
                E += K_E * c["q_C"] * r_vec / (r2 * r)
            mag = float(np.linalg.norm(E))
            max_E = max(max_E, mag)
            u = E / (mag + 1e-12)
            # Log-mapped visual scale & emission intensity
            emission = clamp(math.log10(1.0 + mag / 40.0) / 2.6, 0.05, 1.0)
            probe_data.append({
                "pos": [r4(p[0]), r4(p[1]), r4(p[2])],
                "dir": [r4(u[0]), r4(u[1]), r4(u[2])],
                "E_N_C": r4(mag),
                "emission": r4(emission),
            })

        # Trace 12 3D field lines starting on a small sphere around q1 (+)
        lines = []
        c1 = np.array(charges[0]["pos"])
        c2 = np.array(charges[1]["pos"])
        seed_dirs = []
        for el in (-0.65, 0.0, 0.65):
            for az in (0.0, math.pi / 2, math.pi, 1.5 * math.pi):
                seed_dirs.append([math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)])
        for sd in seed_dirs:
            pt = c1 + 0.055 * np.array(sd)
            pts = [[r4(pt[0]), r4(pt[1]), r4(pt[2])]]
            for _ in range(36):
                E = np.zeros(3)
                for c in charges:
                    rv = pt - np.array(c["pos"])
                    r2 = float(np.dot(rv, rv)) + 1e-5
                    E += K_E * c["q_C"] * rv / (r2 * math.sqrt(r2))
                mag = float(np.linalg.norm(E))
                if mag < 1e-3:
                    break
                pt = pt + 0.022 * (E / mag)
                pts.append([r4(pt[0]), r4(pt[1]), r4(pt[2])])
                if np.linalg.norm(pt - c2) < 0.055 or np.linalg.norm(pt) > 0.72:
                    break
            lines.append(pts)

        # Midpoint E-field readout (exact analytical dipole midpoint)
        E_mid = K_E * (abs(q1_nC) + abs(q2_nC)) * 1e-9 / (half_d ** 2)
        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "charges": [{"id": c["id"], "q_nC": c["q_nC"], "pos": [r4(v) for v in c["pos"]]} for c in charges],
            "E_mid_N_C": r4(E_mid),
            "max_E_N_C": r4(max_E),
            "sep_cm": r4(200.0 * half_d),
            "sensors": probe_data,
            "field_lines": lines,
        })

    return {
        "chapter": 22,
        "title_en": "Electric Field",
        "title_ar": "المجال الكهربائي",
        "formula": "E = k Q / r²",
        "fps": fps,
        "params": {"q1_nC": q1_nC, "q2_nC": q2_nC, "sep_m": sep_m},
        "telemetry_keys": [
            {"key": "E_mid_N_C", "label": "E MID", "unit": "N/C"},
            {"key": "sep_cm", "label": "DIST d", "unit": "cm"},
            {"key": "max_E_N_C", "label": "E PEAK", "unit": "N/C"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 23: Gauss's Law (Glass Gaussian Sphere & Dynamic Flux Arrows)
# ---------------------------------------------------------------------------
def simulate_ch23(fps=30, duration=4.0, sphere_r_m=0.25):
    n_frames = int(fps * duration)
    # 26 Fibonacci-distributed surface normals on the Gaussian sphere
    normals = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    n_pts = 26
    for i in range(n_pts):
        y = 1.0 - (i / float(n_pts - 1)) * 2.0
        r = math.sqrt(max(0.0, 1.0 - y * y))
        th = golden * i
        normals.append([r4(math.cos(th) * r), r4(y), r4(math.sin(th) * r)])

    frames = []
    for idx in range(n_frames):
        t = idx / fps
        # Enclosed charge oscillates smoothly from -8 nC to +8 nC, while an external charge orbits outside
        q_in_nC = 8.0 * math.sin(2.0 * math.pi * t / duration)
        q_out_nC = 5.0
        out_ang = 2.0 * math.pi * t / duration
        out_pos = [r4(0.46 * math.cos(out_ang)), 0.05, r4(0.46 * math.sin(out_ang))]

        phi = (q_in_nC * 1e-9) / EPS_0  # N*m^2/C (exact Gauss's Law, unaffected by q_out!)
        E_surf = abs(phi) / (4.0 * math.pi * sphere_r_m ** 2)
        glow = clamp(abs(q_in_nC) / 8.0, 0.0, 1.0)

        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "q_in_nC": r4(q_in_nC),
            "q_out_nC": q_out_nC,
            "q_out_pos": out_pos,
            "flux_Nm2_C": r4(phi),
            "E_surface_N_C": r4(E_surf),
            "sphere_r_m": sphere_r_m,
            "surface_glow": r4(glow),
            "flux_sign": 1 if q_in_nC >= 0 else -1,
        })

    return {
        "chapter": 23,
        "title_en": "Gauss's Law",
        "title_ar": "قانون غاوس",
        "formula": "Φ = Q_in / ε₀",
        "fps": fps,
        "params": {"sphere_r_m": sphere_r_m, "normals": normals},
        "telemetry_keys": [
            {"key": "q_in_nC", "label": "Q ENCL", "unit": "nC"},
            {"key": "flux_Nm2_C", "label": "FLUX Φ", "unit": "N·m²/C"},
            {"key": "E_surface_N_C", "label": "E SURF", "unit": "N/C"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 24: Electric Potential (3D Topography Mesh & Rolling Test Charge)
# ---------------------------------------------------------------------------
def simulate_ch24(fps=30, duration=4.0, q_pos_nC=5.0, q_neg_nC=-5.0):
    n_frames = int(fps * duration)
    p_pos = np.array([-0.24, 0.0])
    p_neg = np.array([0.24, 0.0])
    soft = 0.095  # softening length to keep 3D peak smooth

    def potential_V(x, z):
        r1 = math.sqrt((x - p_pos[0]) ** 2 + (z - p_pos[1]) ** 2 + soft ** 2)
        r2 = math.sqrt((x - p_neg[0]) ** 2 + (z - p_neg[1]) ** 2 + soft ** 2)
        return K_E * (q_pos_nC * 1e-9 / r1 + q_neg_nC * 1e-9 / r2)

    def grad_V(x, z):
        eps = 1e-4
        dvdx = (potential_V(x + eps, z) - potential_V(x - eps, z)) / (2 * eps)
        dvdz = (potential_V(x, z + eps) - potential_V(x, z - eps)) / (2 * eps)
        return np.array([dvdx, dvdz])

    # Precompute 25x25 potential topography height grid
    grid_n = 25
    xs = np.linspace(-0.55, 0.55, grid_n)
    zs = np.linspace(-0.55, 0.55, grid_n)
    mesh_V = [[r4(potential_V(float(x), float(z))) for x in xs] for z in zs]

    # Integrate rolling positive test charge q_test = +1 nC from high V near q+ down to q-
    pos = np.array([-0.15, 0.14], dtype=float)
    vel = np.array([0.08, 0.02], dtype=float)
    dt = 1.0 / (fps * 8)
    scale_acc = 2.2e-4  # visual time-scaled q/m so roll completes in ~4 s

    frames = []
    for idx in range(n_frames):
        t = idx / fps
        for _ in range(8):
            g = grad_V(pos[0], pos[1])
            # F = -q * grad(V) with gentle viscous damping so charge settles smoothly into well
            acc = -scale_acc * g - 0.85 * vel
            vel += acc * dt
            pos += vel * dt
            pos = np.clip(pos, -0.50, 0.50)

        V_now = potential_V(pos[0], pos[1])
        U_uJ = 1.0e-3 * V_now  # q_test = 1 nC -> U in microjoules = 1e-3 * V
        speed = float(np.linalg.norm(vel))
        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "test_pos": [r4(pos[0]), r4(clamp(V_now / 650.0, -0.35, 0.35)), r4(pos[1])],
            "V_volts": r4(V_now),
            "U_nJ": r4(V_now * 1.0),  # 1 nC * V = nJ
            "speed_m_s": r4(speed),
        })

    return {
        "chapter": 24,
        "title_en": "Electric Potential",
        "title_ar": "الجهد الكهربائي",
        "formula": "V = k Σ qᵢ / rᵢ",
        "fps": fps,
        "params": {
            "q_pos_nC": q_pos_nC,
            "q_neg_nC": q_neg_nC,
            "grid_n": grid_n,
            "extent_m": 0.55,
            "mesh_V": mesh_V,
        },
        "telemetry_keys": [
            {"key": "V_volts", "label": "V PROBE", "unit": "V"},
            {"key": "U_nJ", "label": "U POT", "unit": "nJ"},
            {"key": "speed_m_s", "label": "SPEED", "unit": "m/s"},
        ],
        "frames": frames,
    }


# ---------------------------------------------------------------------------
# Chapter 25: Capacitors & Dielectrics (Sliding Slab + Breakdown Sparks)
# ---------------------------------------------------------------------------
def simulate_ch25(fps=30, duration=4.0, area_cm2=200.0, d_mm=4.0, kappa=4.7, V_max=18000.0):
    n_frames = int(fps * duration)
    A = area_cm2 * 1e-4
    d = d_mm * 1e-3
    C0 = EPS_0 * A / d
    E_breakdown = 3.0e6  # Air breakdown ~3 MV/m (3 kV/mm -> 12 kV at 4 mm)

    frames = []
    events = {}
    for idx in range(n_frames):
        t = idx / fps
        u = t / duration
        # First half: slide dielectric slab from 0% -> 100% insertion at V = 8 kV
        # Second half: ramp voltage from 8 kV -> V_max while pulling slab back slightly -> triggers air gap breakdown!
        if u < 0.5:
            insert = 0.5 * (1.0 - math.cos(math.pi * (u / 0.5)))
            V_src = 8000.0
        else:
            p = (u - 0.5) / 0.5
            insert = 1.0 - 0.45 * p
            V_src = 8000.0 + (V_max - 8000.0) * p

        # Effective capacitance C(x) = C0 * ((1 - x) + kappa * x)
        C = C0 * ((1.0 - insert) + kappa * insert)
        Q = C * V_src
        U_mJ = 0.5 * C * V_src ** 2 * 1e3
        E_field = V_src / d  # V/m
        breakdown = (E_field >= E_breakdown) and (insert < 0.92)
        if breakdown and "breakdown" not in events:
            events["breakdown"] = r4(t)
        polarization_ratio = (1.0 - 1.0 / kappa) * insert

        frames.append({
            "frame": idx + 1,
            "time_s": r4(t),
            "insertion": r4(insert),
            "V_kV": r4(V_src / 1e3),
            "C_pF": r4(C * 1e12),
            "Q_uC": r4(Q * 1e6),
            "U_mJ": r4(U_mJ),
            "E_MV_m": r4(E_field / 1e6),
            "polarization": r4(polarization_ratio),
            "breakdown": bool(breakdown),
        })

    return {
        "chapter": 25,
        "title_en": "Capacitors & Dielectrics",
        "title_ar": "المكثفات والعوازل",
        "formula": "C = κ ε₀ A / d",
        "fps": fps,
        "params": {"area_cm2": area_cm2, "d_mm": d_mm, "kappa": kappa, "E_breakdown_MV_m": 3.0},
        "events": events,
        "telemetry_keys": [
            {"key": "C_pF", "label": "CAP C", "unit": "pF"},
            {"key": "V_kV", "label": "VOLT V", "unit": "kV"},
            {"key": "E_MV_m", "label": "FIELD E", "unit": "MV/m"},
        ],
        "frames": frames,
    }
