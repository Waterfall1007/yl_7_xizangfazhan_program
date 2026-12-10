"""Sample the running game's screenshot at design coordinates.

Blind QA helper: given a screenshot and the canvas reference resolution it was taken
at, crop a design-space rect and report (a) the mean colour, (b) how many pixels are
"bright" (text-like), and (c) optionally the OCR text inside it. That turns "does this
panel look right?" into numbers.

Usage:
  python shot_probe.py 截图.png --canvas 3096x1204 --rect 2675,398,380,33 --ocr
  python shot_probe.py 截图.png --rect 2672,160,394,41 --colors
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("png")
    ap.add_argument("--canvas", default="3096x1204")
    ap.add_argument("--rect", action="append", required=True,
                    help="design-space x,y,w,h（可多次）")
    ap.add_argument("--label", action="append", default=[])
    ap.add_argument("--ocr", action="store_true")
    ap.add_argument("--colors", action="store_true", help="打印出现最多的几种颜色")
    ap.add_argument("--outdir", default="tools/uivision/out/_probe")
    a = ap.parse_args()

    cw, ch = (int(v) for v in a.canvas.lower().split("x"))
    im = Image.open(a.png).convert("RGB")
    W, H = im.size
    sx, sy = W / cw, H / ch
    print(f"# {a.png} {W}x{H}  设计画布 {cw}x{ch}  缩放 {sx:.4f}x{sy:.4f}")

    os.makedirs(a.outdir, exist_ok=True)
    for i, spec in enumerate(a.rect):
        x, y, w, h = (float(v) for v in spec.split(","))
        box = (round(x * sx), round(y * sy), round((x + w) * sx), round((y + h) * sy))
        crop = im.crop(box)
        arr = np.asarray(crop).astype(int)
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        name = a.label[i] if i < len(a.label) else spec
        print(f"\n## {name}  rect=({x:g},{y:g}) {w:g}x{h:g}  像素框={box}  实际尺寸={crop.size}")
        print(f"   均色 #{int(arr[:,:,0].mean()):02X}{int(arr[:,:,1].mean()):02X}{int(arr[:,:,2].mean()):02X}"
              f"   亮度 均值={lum.mean():.0f} max={lum.max():.0f}"
              f"   亮度>170 的像素占比={100*(lum>170).mean():.1f}%")
        if a.colors:
            flat = arr.reshape(-1, 3)
            vals, counts = np.unique(flat, axis=0, return_counts=True)
            order = np.argsort(-counts)[:5]
            for k in order:
                r, g, b = vals[k]
                print(f"      #{r:02X}{g:02X}{b:02X}  {100*counts[k]/len(flat):5.1f}%")
        path = os.path.join(a.outdir, f"r{i}.png")
        # OCR 需要放大
        big = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
        big.save(path)
        if a.ocr:
            ps = r".\tools\uivision\ocr_words.ps1"
            out = os.path.join(a.outdir, f"r{i}.json")
            cmd = ["powershell", "-NoProfile", "-Command",
                   f"$sb=[scriptblock]::Create((Get-Content -Raw '{ps}')); "
                   f"& $sb -ImagePath '{os.path.abspath(path)}' -OutJson '{os.path.abspath(out)}'"]
            subprocess.run(cmd, capture_output=True)
            try:
                j = json.load(open(out, encoding="utf-8"))
                txt = " | ".join(l["text"] for l in j["lines"])
                print(f"   OCR: [{txt}]")
            except Exception as e:  # noqa: BLE001
                print("   OCR: (失败)", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
