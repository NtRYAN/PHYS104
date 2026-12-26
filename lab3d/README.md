# PHYS 104 Modular 3D Physics, Cycles & EffectCraft Pipeline (Chapters 22–32)

Complete 4-layer simulation and visualization pipeline covering all **11 chapters** (Ch. 22 to Ch. 32) of PHYS 104:

1. **Python SI Physics Engine (`physics/`)** — NumPy + SciPy solvers (Coulomb/dipole, Gauss flux, potential topography, dielectric breakdown, electron drift & Joule heating, DC Modified Nodal Analysis MNA, RK45 Lorentz helix, Biot-Savart/solenoid compasses, Faraday induction, RL switch back-EMF arc flash, and AC RLC resonance) exporting frame-by-frame JSON to `data/ch22.json`–`data/ch32.json`.
2. **Interactive 3D Web Simulator (`web/lab3d.js` + `web/lab3d.css`)** — Real-time Three.js WebGL simulator with `OrbitControls`, live physics sliders, draggable/selectable multimeter probes (Ch. 27), interactive RL knife switch arc trigger (Ch. 31), live oscilloscope, and Cycles studio render toggle.
3. **Blender 4.2 Cycles PBR Renderer (`blender/render_chapters.py`)** — Reads `data/chXX.json`, builds photorealistic Cycles studio scenes for all 11 chapters, persists `.blend` files, and outputs Cycles PNG stills/sequences in `renders/`.
4. **EffectCraft HUD & Project Automation (`effectcraft/`)** — Pillow transparent `1600×900` telemetry HUD frames + standalone JS expressions (`hud/expressions/`) + EffectCraft CLI `.ecproj` builder (`build_project.py`).

## Quick Commands
```powershell
# 1. Run all 11 physics simulations -> data/ch22.json .. ch32.json
& "C:\Users\wrl51\.gemini\antigravity\scratch\phys104-lab-env\Scripts\python.exe" -m physics.run_all

# 2. Generate transparent EffectCraft HUD previews + JS expressions
& "C:\Users\wrl51\.gemini\antigravity\scratch\phys104-lab-env\Scripts\python.exe" effectcraft/hud_generator.py --preview-only

# 3. Render any chapter in Blender 4.2 Cycles headless
& "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" -b --factory-startup --python blender/render_chapters.py -- --chapter 31 --frame 56 --samples 64 --save-blend renders/ch31.blend

# 4. Build EffectCraft project (.ecproj or commands JSON)
& "C:\Users\wrl51\.gemini\antigravity\scratch\phys104-lab-env\Scripts\python.exe" effectcraft/build_project.py --chapter 31
```
