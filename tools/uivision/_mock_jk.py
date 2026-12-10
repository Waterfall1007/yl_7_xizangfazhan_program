# -*- coding: utf-8 -*-
"""Mock-render the two 检卡 modules straight from 人员panel.prefab, in real draw order.

Walks each module's subtree in sibling order and paints every active Image with its
actual sprite (resolved through out/guid_index.json), then every active Text (Legacy)
at its own rect. Flat-colour blocks that the prefab expresses as an untinted Image
with no sprite are skipped, so module bodies are pre-filled with their design colour.

Usage: python _mock_jk.py
"""
import argparse
import io
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont
import numpy as np

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

HERE = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(HERE, 'out', 'guid_index.json')
PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
DESIGN = r'tools\uivision\out\安全集成平台-人员定位@2x.png'
S = 2
CANVAS = (3096, 1204)
PAGE_BG = (9, 42, 101)
BODY = (1, 23, 52)
FONT_PATH = r'C:\Windows\Fonts\msyh.ttc'

MODULES = [('3451523995723132793', (1, 23, 52)), ('3428605403639540078', (1, 23, 52))]
FILLS = {  # flat fills the prefab baked into an Image's m_Color
    '6099343473099562088': (1, 23, 52),
    '8503649088081522314': (1, 23, 52),
    '8890505561898337237': (26, 46, 82),
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(HERE, 'out', 'jk_mock.png'))
    ap.add_argument('--diff', default=os.path.join(HERE, 'out', 'jk_mock_diff.png'))
    ap.add_argument('--crop', default='467,114,877,1147')
    a = ap.parse_args()

    docs, gos, trs, rows, root = A.layout(PREFAB, *CANVAS)
    raw = io.open(PREFAB, encoding='utf-8', errors='replace').read()
    inv = {}
    if os.path.isfile(IDX):
        inv = {k: v for k, v in json.load(io.open(IDX, encoding='utf-8-sig')).items()}

    def comps(fid):
        go = trs[fid]['go']
        out = []
        for _did, (cls, body) in docs.items():
            if cls != '114':
                continue
            if re.search(r'm_GameObject: \{fileID: %s\}' % go, body):
                out.append(body if isinstance(body, str) else '')
        return out

    def image_info(fid):
        for body in comps(fid):
            sp = re.search(r'm_Sprite: \{fileID: (\d+)(?:, guid: (\w+))?', body)
            if not sp:
                continue
            col = re.search(r'm_Color: \{r: ([-\d.e]+), g: ([-\d.e]+), b: ([-\d.e]+), a: ([-\d.e]+)', body)
            rgb = None
            if col:
                rgb = tuple(max(0, min(255, int(round(float(v) * 255)))) for v in col.groups()[:3])
            guid = sp.group(2)
            path = inv.get(guid) if guid else None
            return rgb, path
        return None, None

    def text_info(fid):
        for body in comps(fid):
            txt = re.search(r'm_Text: (.*)', body)
            if not txt:
                continue
            val = txt.group(1).strip()
            val = val.strip('"').strip("'")
            try:
                val = val.encode().decode('unicode_escape')
            except Exception:
                pass
            fs = re.search(r'm_FontSize: (\d+)', body)
            col = re.search(r'm_Color: \{r: ([-\d.e]+), g: ([-\d.e]+), b: ([-\d.e]+)', body)
            rgb = (255, 255, 255)
            if col:
                rgb = tuple(max(0, min(255, int(round(float(v) * 255)))) for v in col.groups())
            return val, (int(fs.group(1)) if fs else 16), rgb
        return None

    canvas = Image.new('RGB', (CANVAS[0] * S, CANVAS[1] * S), PAGE_BG)
    draw = ImageDraw.Draw(canvas)

    def rect_top(fid):
        x, y, w, h = rows[fid]['rect']
        return x, CANVAS[1] - (y + h), w, h

    def paint(fid):
        x, top, w, h = rect_top(fid)
        box = [round(x * S), round(top * S), round((x + w) * S), round((top + h) * S)]
        if box[2] <= box[0] or box[3] <= box[1]:
            return
        rgb, path = image_info(fid)
        if path and os.path.isfile(path):
            src = Image.open(path).convert('RGBA')
            src = src.resize((max(1, box[2] - box[0]), max(1, box[3] - box[1])), Image.LANCZOS)
            canvas.paste(src, (box[0], box[1]), src)
        elif fid in FILLS:
            draw.rectangle(box, fill=FILLS[fid])
        elif rgb and rgb != (255, 255, 255):
            draw.rectangle(box, fill=rgb)

    for fid in FILLS:
        paint(fid)
        print('  fill', fid)

    painted = 0

    def walk(fid, visible, seen):
        nonlocal painted
        if fid in seen or fid not in trs:
            return
        seen.add(fid)
        vis = visible and gos.get(trs[fid]['go'], {}).get('active', True)
        if vis and fid in rows:
            paint(fid)
            painted += 1
            t = text_info(fid)
            if t and t[0].strip():
                val, fs, rgb = t
                x, top, w, h = rect_top(fid)
                font = ImageFont.truetype(FONT_PATH, max(8, round(fs * S * 0.98)))
                align = 3  # TextAnchor: 0..2 top row, 3..5 middle, 6..8 bottom
                body = [b for b in comps(fid) if 'm_Text:' in b]
                if body:
                    m = re.search(r'm_Alignment: (\d)', body[0])
                    if m:
                        align = int(m.group(1))
                hx = align % 3          # 0 left / 1 centre / 2 right
                vy = align // 3         # 0 top / 1 middle / 2 bottom
                anchor_x = (x if hx == 0 else (x + w / 2.0) if hx == 1 else x + w) * S
                anchor_y = (top if vy == 0 else top + h / 2.0 if vy == 1 else top + h) * S
                anchor = ('l' if hx == 0 else 'm' if hx == 1 else 'r') + \
                         ('a' if vy == 0 else 'm' if vy == 1 else 'd')
                draw.text((anchor_x, anchor_y), val, font=font, fill=rgb, anchor=anchor)
        for c in trs[fid]['children']:
            walk(c, vis, seen)

    for mod_root, _bg in MODULES:
        walk(mod_root, True, set())

    canvas.save(a.out)
    print('painted %d nodes' % painted)

    x0, y0, x1, y1 = (int(v) for v in a.crop.split(','))
    design = Image.open(DESIGN).convert('RGB')
    box = (x0 * S, y0 * S, x1 * S, y1 * S)
    dcrop, mcrop = design.crop(box), canvas.crop(box)
    d = np.abs(np.asarray(dcrop, np.int16) - np.asarray(mcrop, np.int16)).sum(2)
    print('diff mean %.2f  >32: %.2f%%' % (d.mean(), 100.0 * (d > 32).mean()))

    side = Image.new('RGB', (dcrop.width * 3 + 40, dcrop.height), (0, 0, 0))
    side.paste(dcrop, (0, 0))
    side.paste(mcrop, (dcrop.width + 20, 0))
    heat = np.zeros((d.shape[0], d.shape[1], 3), np.uint8)
    heat[..., 0] = np.clip(d, 0, 255)
    heat[..., 1] = np.clip(d // 3, 0, 255)
    side.paste(Image.fromarray(heat), (dcrop.width * 2 + 40, 0))
    side = side.resize((side.width // 2, side.height // 2), Image.LANCZOS)
    side.save(a.diff)
    print('wrote %s and %s' % (a.out, a.diff))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
