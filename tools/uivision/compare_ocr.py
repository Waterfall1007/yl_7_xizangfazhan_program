import json
S = 2520/3096.0   # 渲染缩放（宽度基准）
design = json.load(open(r"tools/uivision/out/首页.ocr.merged.json", encoding="utf-8"))["lines"]
render = json.load(open(r"tools/uivision/out/截图3.ocr.json", encoding="utf-8"))["lines"]

def norm(s): return s.replace(" ", "").replace("．", ".").replace("：", ":")

print(f"缩放 = {S:.4f}   设计 {len(design)} 行 / 渲染 {len(render)} 行")
print("\n=== 顶部区域（设计 y<95）逐项对照 ===")
print(f"{'设计文字':22s} {'设计(x,y)':>16} {'预期渲染x':>9} {'实测渲染x':>9} {'Δx':>6} {'Δy':>6}")
for d in sorted(design, key=lambda r: (r["y"], r["x"])):
    if d["y"] > 95: continue
    dx, dy = d["x"], d["y"]
    ex, ey = dx*S, dy*S
    best, bd = None, 1e9
    for r in render:
        dist = abs(r["x"]-ex) + abs(r["y"]-ey)
        if dist < bd:
            bd, best = dist, r
    if best and bd < 60:
        print(f"{norm(d['text'])[:20]:22s} ({dx:5.0f},{dy:3.0f}) {ex:9.1f} {best['x']:9.1f} "
              f"{best['x']-ex:+6.1f} {best['y']-ey:+6.1f}   「{norm(best['text'])[:18]}」")
    else:
        print(f"{norm(d['text'])[:20]:22s} ({dx:5.0f},{dy:3.0f}) {ex:9.1f} {'——':>9}   未找到对应")
