"""Audit the 资源数字化平台 page against the design values we agreed on.

Run while Unity is closed, before handing the prefab back: prints PASS/FAIL per check so
the state can be confirmed without opening the editor.
"""
import re
import sys

sys.path.insert(0, "tools/uivision")
from apply_rect import layout
from prefab_tree import parse

P = "Assets/UIPerfabs/矿体panel.prefab"
docs, gos, trs, rows, root = layout(P, 3096, 1204)
docs2, _ = parse(P)

fails = []
MONTH_VALUE_FID = "2191584147456438039"     # 月计划采矿量 后面的数字


def path_of(fid):
    parts, cur = [], fid
    while cur is not None and cur in rows:
        parts.append(rows[cur]["name"])
        cur = rows[cur]["parent"]
    return "/".join(reversed(parts))


def rect_of(name, nth=0):
    hits = [f for f in rows if rows[f]["name"] == name]
    if len(hits) <= nth:
        return None
    r = rows[hits[nth]]["rect"]
    return (round(r[0], 1), round(1204 - (r[1] + r[3]), 1), round(r[2], 1), round(r[3], 1))


def rect_of_fid(fid):
    r = rows[fid]["rect"]
    return (round(r[0], 1), round(1204 - (r[1] + r[3]), 1), round(r[2], 1), round(r[3], 1))


def comp(go, key):
    for did, (cls, body) in docs2.items():
        if cls != "114":
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if not m or m.group(1) != go:
            continue
        v = re.search(r"^  " + key + r": .*$", body, re.M)
        if v:
            return v.group(0).split(":", 1)[1].strip()
    return None


def nums(s):
    return [float(x) for x in re.findall(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", s or "")]


def color_hex(go):
    v = comp(go, "m_Color")
    if not v:
        return None
    n = nums(v)
    return "#%02X%02X%02X" % tuple(round(x * 255) for x in n[:3])


def alpha(go):
    n = nums(comp(go, "m_Color"))
    return round(n[3], 2) if len(n) >= 4 else None


def fs_of_fid(fid):
    go = trs[fid]["go"]
    for did, (cls, body) in docs2.items():
        if cls != "114":
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if not m or m.group(1) != go:
            continue
        f = re.search(r"^ +m_FontSize: ([\d.]+)", body, re.M)
        if f:
            return float(f.group(1))
    return None


def fid_of_text(text):
    for fid in rows:
        if rows[fid]["text"].strip() == text:
            return fid
    return None


def check(label, got, want):
    ok = got == want
    if not ok:
        fails.append(label)
    print(f"  {'PASS' if ok else 'FAIL'}  {label:<32} got={got}  want={want}")


print("=== 模块一 全矿三级矿量 ===")
check("框体", rect_of("框体", 0), (28.2, 148.9, 410.0, 280.0))
check("面板标题字号", fs_of_fid(fid_of_text("全矿三级矿量")), 16.0)
check("环标签 字号/颜色", (fs_of_fid(fid_of_text("开拓")), color_hex(trs[fid_of_text("开拓")]["go"])),
      (12.0, "#FFFFFF"))
check("列标题 字号/颜色", (fs_of_fid(fid_of_text("开拓(t)")), color_hex(trs[fid_of_text("开拓(t)")]["go"])),
      (12.0, "#FFFFFF"))
check("月计划标题文字", [r["text"] for r in rows.values() if "月计划" in r["text"] and "：" in r["text"]][:1],
      ["月计划采矿量(t)："])
check("月计划数值 字号/颜色/位置",
      (fs_of_fid(MONTH_VALUE_FID), color_hex(trs[MONTH_VALUE_FID]["go"]), rect_of_fid(MONTH_VALUE_FID)),
      (20.0, "#1DFFF4", (189.1, 386.3, 102.3, 30.0)))

print("=== 三率指标 / 数据台账 ===")
bars = [f for f in rows if rows[f]["name"] == "表头底"]
check("表头底数量", len(bars), 2)
for f in bars:
    check(f"表头底@{round(rows[f]['rect'][0],1)} alpha", alpha(trs[f]["go"]), 0.1)
check("卡片整行底图", rect_of("卡行底图"), (2675.4, 399.6, 379.0, 31.0))
tb = [f for f in bars if round(rows[f]["rect"][0], 1) == 2675.4]
check("台账表头底", rect_of_fid(tb[0]) if tb else None, (2675.4, 436.2, 379.0, 40.0))
cols = sorted({round(rows[f]["rect"][0], 1) for f in rows
               if rows[f]["text"].strip() in ("中断", "资源量（t）", "平均品味（%）", "金属量（t）")})
check("表头/表体 列对齐", cols, [2687.9, 2753.1, 2848.6, 2963.1])

print("=== 矿体列表 ===")
check("列表框底", rect_of("列表框底"), (457.2, 115.2, 226.3, 531.0))
content = [f for f in rows if path_of(f).endswith("Scroll/Viewport/Content") and "矿体列表" in path_of(f)]
if content:
    go = trs[content[0]]["go"]
    en = {}
    for did, (cls, body) in docs2.items():
        if cls != "114":
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if not m or m.group(1) != go:
            continue
        e = re.search(r"^  m_Enabled: (\d)", body, re.M)
        if "59f81469" in body:
            en["vlg"] = e.group(1) if e else "?"
        if "3245ec92" in body:
            en["csf"] = e.group(1) if e else "?"
    check("列表 Content 布局组/适配器已关", (en.get("vlg"), en.get("csf")), ("0", "0"))

s = open(P, encoding="utf-8").read()
check("箭头贴图字段", ("arrowDown" in s, "arrowRight" in s), (True, True))
script = open("Assets/tools/PullDownList/Kuangti_List.cs", "rb").read().decode("gbk", errors="replace")
check("脚本箭头尺寸 19px", "new Vector2(19f, 19f)" in script, True)

print()
print(f"!! {len(fails)} 项未通过: " + "、".join(fails) if fails else "全部通过 ✓")
