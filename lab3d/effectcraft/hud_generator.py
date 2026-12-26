"""
PHYS 104 EffectCraft Live Telemetry HUD & JS Expression Generator (Chapters 22–32).
Uses Pillow to bake transparent 1600x900 HUD overlays + standalone EffectCraft JS expressions
matching the exact aesthetic of PHYS 104 (#0a0a12 obsidian glass, #b5a8ff lavender, #f2ff00 acid).
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
YELLOW = "#f2ff00"
LAV = "#b5a8ff"
WHITE = "#f4f4f5"
MUTED = "#9f9db2"


def load_font(size):
    for name in ("consolab.ttf", "DejaVuSansMono.ttf", "arialbd.ttf", "Menlo.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def render_hud_frame(data, frame_idx, out_png):
    frames = data["frames"]
    f = frames[min(len(frames) - 1, max(0, frame_idx))]
    fps = data["fps"]
    t_keys = data["telemetry_keys"]

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    f_sm = load_font(17)
    f_md = load_font(22)
    f_lg = load_font(32)

    def panel(rect):
        g.rounded_rectangle(rect, radius=24, fill=(10, 10, 18, 226), outline=(215, 210, 255, 145), width=2)

    # Top-left: Chapter title + live oscillating telemetry waveform plot
    panel((32, 28, 550, 232))
    g.text((58, 44), f"PHYS 104  ·  CH {data['chapter']}  ·  {data['title_en'].upper()}", LAV, font=f_sm)
    g.text((58, 72), data["formula"], WHITE, font=f_md)

    # Waveform grid
    gx0, gy0, gx1, gy1 = 58, 110, 522, 210
    for i in range(9):
        x = gx0 + i * (gx1 - gx0) // 8
        g.line((x, gy0, x, gy1), "#323242")
    for j in range(5):
        y = gy0 + j * (gy1 - gy0) // 4
        g.line((gx0, y, gx1, y), "#323242")

    # Plot primary telemetry key over time up to frame_idx
    primary_key = t_keys[0]["key"]
    vals = [float(fr[primary_key]) for fr in frames]
    vmax = max(abs(min(vals)), abs(max(vals)), 1e-6)
    pts = []
    for k in range(frame_idx + 1):
        px = gx0 + (gx1 - gx0) * (k / max(1, len(frames) - 1))
        py = (gy0 + gy1) * 0.5 - ((gy1 - gy0) * 0.42) * (vals[k] / vmax)
        pts.append((px, py))
    if len(pts) > 1:
        g.line(pts, YELLOW, width=3)
    if pts:
        cx, cy = pts[-1]
        g.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=YELLOW)

    # Top-right: 3-channel SI live readout card
    panel((1068, 28, 1568, 232))
    for i, spec in enumerate(t_keys[:3]):
        col = YELLOW if i == 0 else LAV
        rx = 1094 + i * 158
        g.text((rx, 48), spec["label"], col, font=f_sm)
        val = f[spec["key"]]
        g.text((rx, 80), f"{val:.2f}" if isinstance(val, float) else str(val), WHITE, font=f_lg)
        g.text((rx, 122), spec["unit"], MUTED, font=f_sm)

    status = "BREAKDOWN" if f.get("breakdown") else ("ARC FLASH" if f.get("arc_intensity", 0) > 0.25 else "LIVE SI")
    g.text((1094, 178), f"t = {f['time_s']:05.3f} s   ·   {fps} FPS   ·   {status}", YELLOW if status != "LIVE SI" else LAV, font=f_sm)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png, compress_level=3)


def export_js_expressions(data, expr_dir):
    expr_dir.mkdir(parents=True, exist_ok=True)
    fps = data["fps"]
    for spec in data["telemetry_keys"]:
        key = spec["key"]
        values = [round(float(fr[key]), 4) for fr in data["frames"]]
        js = (
            f"var data={json.dumps(values)};\n"
            f"var k=Math.min(data.length-1,Math.max(0,Math.floor(time*{fps}+0.00001)));\n"
            f"data[k];\n"
        )
        (expr_dir / f"ch{data['chapter']}_{key}.js").write_text(js, encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description="Generate EffectCraft transparent HUD frames & JS expressions")
    p.add_argument("--chapters", nargs="*", type=int, default=list(range(22, 33)))
    p.add_argument("--preview-only", action="store_true", help="Render 1 representative preview frame per chapter")
    args = p.parse_args()

    base = Path(__file__).resolve().parent.parent
    data_dir = base / "data"
    hud_dir = base / "hud"

    for ch in args.chapters:
        data = json.loads((data_dir / f"ch{ch}.json").read_text(encoding="utf-8"))
        export_js_expressions(data, hud_dir / "expressions")
        if args.preview_only:
            mid = int(len(data["frames"]) * 0.55)
            out = hud_dir / f"ch{ch}_hud_preview.png"
            render_hud_frame(data, mid, out)
            print(f"[HUD CH {ch}] preview -> {out.name}")
        else:
            ch_dir = hud_dir / f"ch{ch}"
            for i in range(len(data["frames"])):
                render_hud_frame(data, i, ch_dir / f"hud_{i+1:04d}.png")
            print(f"[HUD CH {ch}] baked {len(data['frames'])} frames -> {ch_dir}")


if __name__ == "__main__":
    main()
