"""Is the panel slice misaligned, or just composited over a flat background?

Blends the slice over the DESIGN background (outside-panel pixels are left as the
design itself) and reports the diff for a small grid of integer shifts. A minimum at
shift (0,0) means the rect written into the prefab is geometrically correct and the
remaining residual comes from the flat stand-in background, not from placement.

Usage: python _align_panel.py
"""
from PIL import Image
import numpy as np

SLICES = r"..\..\Assets\UI\安全集成平台_slices"
DESIGN = r"out\安全集成平台-视频监控@2x.png"
S = 2

# panel rect in design space
PX, PY, PW, PH = 28.2, 177.2, 410.0, 550.2
design = np.asarray(Image.open(DESIGN).convert("RGB"), dtype=np.float64)
slice_img = Image.open(f"{SLICES}\\安全集成平台-视频监控-列表框.png").convert("RGBA")
sw, sh = round(PW * S), round(PH * S)
sl = np.asarray(slice_img.resize((sw, sh), Image.LANCZOS), dtype=np.float64)

x0, y0 = round(PX * S), round(PY * S)


def diff_at(dx, dy):
    """Composite the slice (shifted) over the design's own background pixels."""
    bx, by = x0 + dx, y0 + dy
    base = design[by:by + sh, bx:bx + sw]
    if base.shape[:2] != (sh, sw):
        return None
    a = sl[..., 3:4] / 255.0
    comp = sl[..., :3] * a + base * (1 - a)
    return float(np.abs(comp - base).mean())


print("shift -> mean|design - composite over design bg|")
best = (1e9, 0, 0)
for dy in range(-6, 7, 2):
    row = []
    for dx in range(-6, 7, 2):
        v = diff_at(dx, dy)
        row.append("  n/a" if v is None else f"{v:6.2f}")
        if v is not None and v < best[0]:
            best = (v, dx, dy)
    print(f"dy={dy:+3d}: " + " ".join(row))
print(f"best shift = ({best[1]:+d},{best[2]:+d}) mean {best[0]:.2f}")

# Interior-only structural check: bright border lines of the panel.
print("\nborder profile (design vs slice alpha>200 rows/cols near panel edges):")
a = sl[..., 3] / 255.0
print("  slice alpha: mean %.3f  max %.3f  >0.5 share %.1f%%"
      % (a.mean(), a.max(), (a > 0.5).mean() * 100))
