"""一次性排查：视频墙相关节点的原始 RectTransform 值 + 组件清单。
用法：python _probe_video.py <prefab>"""
import re, sys
from prefab_tree import parse, build

P = sys.argv[1]
docs, order = parse(P)
gos, trs = build(docs)
known = set(docs)


def path(fid, limit=16):
    out, cur, g = [], fid, 0
    while cur and cur != "0" and g < limit:
        t = trs.get(cur)
        if not t:
            break
        out.append(gos.get(t["go"], {}).get("name", "?"))
        cur = t["father"]
        g += 1
    return "/".join(reversed(out))


def comps_of(go_fid):
    """列出 GameObject 的组件：class 号 + 关键字段"""
    out = []
    body = docs[go_fid][1]
    for ref in re.findall(r"component: \{fileID: (-?\d+)\}", body):
        if ref not in docs:
            continue
        cls, cb = docs[ref]
        tag = {"4": "Transform", "224": "RectTransform", "114": "MonoBehaviour",
               "222": "CanvasRenderer", "223": "Canvas"}.get(cls, f"class{cls}")
        enabled = (re.search(r"m_Enabled: (\d)", cb) or [None, "?"])[1]
        extra = ""
        for k, v in (("LayoutGroup", r"m_Padding:"), ("ContentSizeFitter", r"m_HorizontalFit:"),
                     ("LayoutElement", r"m_MinWidth:"), ("GridLayoutGroup", r"m_CellSize:"),
                     ("AspectRatioFitter", r"m_AspectMode:"), ("RawImage", r"m_Texture:")):
            if re.search(v, cb):
                extra += f" <{k}>"
        out.append(f"{tag}#{ref}(en={enabled}){extra}")
    return out


TARGETS = ("视频墙", "videos", "videoitem")
for fid, t in trs.items():
    name = gos.get(t["go"], {}).get("name", "?")
    if not any(name == x or name.startswith(x) for x in TARGETS):
        continue
    p = path(fid)
    print(f"\n### {p}")
    print(f"    active={gos.get(t['go'],{}).get('active')} "
          f"amin={t['amin']} amax={t['amax']} pivot={t['pivot']} "
          f"pos={t['pos']} sizeDelta={t['size']}")
    for c in comps_of(t["go"]):
        print(f"    - {c}")
    for c in t["children"]:
        if c in trs:
            cn = gos.get(trs[c]["go"], {}).get("name", "?")
            print(f"      child: {cn}")
