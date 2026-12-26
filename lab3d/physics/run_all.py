"""PHYS 104 Master Physics Runner — Simulates all 11 chapters (Ch. 22–32) to JSON."""
import argparse
import json
from pathlib import Path

from .chapters_22_25 import simulate_ch22, simulate_ch23, simulate_ch24, simulate_ch25
from .chapters_26_29 import simulate_ch26, simulate_ch27, simulate_ch28, simulate_ch29
from .chapters_30_32 import simulate_ch30, simulate_ch31, simulate_ch32

SIMULATORS = {
    22: simulate_ch22,
    23: simulate_ch23,
    24: simulate_ch24,
    25: simulate_ch25,
    26: simulate_ch26,
    27: simulate_ch27,
    28: simulate_ch28,
    29: simulate_ch29,
    30: simulate_ch30,
    31: simulate_ch31,
    32: simulate_ch32,
}


def run_all(chapters=None, fps=30, duration=4.0, out_dir=None):
    base = Path(__file__).resolve().parent.parent
    out = Path(out_dir) if out_dir else (base / "data")
    out.mkdir(parents=True, exist_ok=True)
    target = chapters or sorted(SIMULATORS.keys())

    manifest = []
    for ch in target:
        data = SIMULATORS[ch](fps=fps, duration=duration)
        fp = out / f"ch{ch}.json"
        fp.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")
        manifest.append({
            "chapter": ch,
            "title_en": data["title_en"],
            "title_ar": data["title_ar"],
            "formula": data["formula"],
            "frames": len(data["frames"]),
            "fps": data["fps"],
            "file": f"data/ch{ch}.json",
            "events": data.get("events", {}),
        })
        print(f"[CH {ch}] {data['title_en']:<28} -> {len(data['frames'])} frames ({fp.stat().st_size:,} bytes)")

    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Run PHYS 104 physics simulations (Chapters 22–32)")
    p.add_argument("--chapters", nargs="*", type=int, default=None)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--duration", type=float, default=4.0)
    args = p.parse_args()
    run_all(chapters=args.chapters, fps=args.fps, duration=args.duration)
