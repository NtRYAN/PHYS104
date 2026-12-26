"""
EffectCraft CLI Project Builder for PHYS 104 Chapters 22–32.
Mirrors rlc/effectcraft.py protocol: composes Cycles render sequences + Pillow HUD sequences
+ physics event markers into an editable .ecproj file.

Usage:
  python build_project.py --chapter 22 [path/to/effectcraft-cli.exe]
"""
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def build_commands(chapter, data, base_dir):
    steps = []
    def cmd(cid, **params):
        steps.append({"command": cid, "params": params})

    fps = data["fps"]
    duration = len(data["frames"]) / fps
    cmd("comp.new", name=f"PHYS104 CH{chapter} | {data['title_en']}", width=1600, height=900,
        frameRate=fps, duration=duration, background="#090910", open=True)
    cmd("layer.newSolid", name="ObsidianStudio", width=1600, height=900, color="#090910")

    render_seq = base_dir / "renders" / f"ch{chapter}" / "frame_0001.png"
    hud_seq = base_dir / "hud" / f"ch{chapter}" / "hud_0001.png"
    for seq_path, label in [(render_seq, f"Cycles | CH{chapter}"), (hud_seq, f"HUD | CH{chapter}")]:
        if seq_path.is_file():
            cmd("file.import", paths=[str(seq_path)], sequence=True, frameRate=fps, addToComp=True)
            cmd("layer.transform", layer="#1", op="fit")
            cmd("layer.rename", layer="#1", name=label)

    for ev_key, ev_t in data.get("events", {}).items():
        if 0 <= ev_t < duration:
            cmd("comp.addMarker", time=ev_t, comment=f"{ev_key} | {ev_t:.4f} s")
    return steps


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--chapter", type=int, required=True)
    p.add_argument("--cli", type=str, default="")
    p.add_argument("--export-commands", action="store_true")
    args = p.parse_args()

    base = Path(__file__).resolve().parent.parent
    data = json.loads((base / "data" / f"ch{args.chapter}.json").read_text(encoding="utf-8"))
    steps = build_commands(args.chapter, data, base)

    if args.export_commands:
        out = base / "effectcraft" / f"ch{args.chapter}_commands.json"
        out.write_text(json.dumps(steps, indent=2), encoding="utf-8")
        print(f"Exported EffectCraft command script -> {out}")
        return

    cli = args.cli or shutil.which("effectcraft-cli") or next(
        (Path(os.getenv("LOCALAPPDATA", ".")) / "Programs/ArtCraft").glob("*/effectcraft-cli.exe"), None
    )
    if not cli:
        out = base / "effectcraft" / f"ch{args.chapter}_commands.json"
        out.write_text(json.dumps(steps, indent=2), encoding="utf-8")
        print(f"effectcraft-cli not found; saved commands manifest -> {out}")
        return

    with tempfile.TemporaryDirectory() as tmp:
        cfile = Path(tmp) / "build.json"
        cfile.write_text(json.dumps(steps), encoding="utf-8")
        out_proj = base / "effectcraft" / f"PHYS104_CH{args.chapter}.ecproj"
        subprocess.run([str(cli), "run", "--empty", "--commands", str(cfile), "--save-as", str(out_proj)], cwd=base, check=True)
        print(f"Built EffectCraft project -> {out_proj}")


if __name__ == "__main__":
    main()
