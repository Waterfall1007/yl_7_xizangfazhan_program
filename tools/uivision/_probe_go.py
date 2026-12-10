#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Probe a prefab/scene node: its components, and resolved script/sprite asset paths.

Usage:
  python _probe_go.py <prefab> <name-substring> [--all] [--assets <root>]

Prints every GameObject whose name contains the substring (case-insensitive),
with active state, rect, and each component: type + (for MonoBehaviour) the
script guid resolved to an Assets/... path, and (for Image) the sprite path.
"""
import sys, os, io, re, glob, json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ASSETS = None
GUID_CACHE = {}


CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "guid_cache.json")


def load_cache():
    try:
        with open(CACHE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_cache(d):
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as f:
            json.dump(d, f)
    except Exception:
        pass


IDX = {}


def load_index():
    """guid -> asset path index, built by: see _build_guid_index (out/guid_index.json)."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "guid_index.json")
    try:
        with open(p, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return {}


def resolve(guid, idx=None):
    if not guid:
        return None
    if guid in IDX:
        return IDX[guid]
    if not IDX:
        IDX.update(load_index())
        if guid in IDX:
            return IDX[guid]
    return None


def parse(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        txt = f.read()
    docs = {}
    for m in re.finditer(r"^--- !u!(\d+) &(\d+)(.*?)\n(.*?)(?=^--- !u!|\Z)",
                         txt, re.M | re.S):
        cls, fid, hdr, body = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        docs[fid] = (cls, hdr, body)
    return docs, txt


def unesc(s):
    """Decode Unity YAML escaped scalar (\\uXXXX) and strip surrounding quotes."""
    s = s.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)


def go_name(body):
    m = re.search(r"^  m_Name:\s*(.*)$", body, re.M)
    return unesc(m.group(1)) if m else "?"


def main():
    global ASSETS
    args = [a for a in sys.argv[1:]]
    scripts_only = "--scripts" in args
    if scripts_only:
        args.remove("--scripts")
    assets = None
    if "--assets" in args:
        i = args.index("--assets")
        assets = args[i + 1]
        del args[i:i + 2]
    if len(args) < 1:
        print(__doc__)
        return
    prefab, needle = args[0], (args[1] if len(args) > 1 else "")
    ASSETS = os.path.abspath(assets or os.path.join(os.path.dirname(prefab), "..", ".."))
    IDX.update(load_index())
    docs, _ = parse(prefab)

    hits = []
    for fid, (cls, hdr, body) in docs.items():
        if cls != 1:
            continue
        nm = go_name(body)
        if needle.lower() in nm.lower():
            hits.append((fid, nm, body))
    if not hits:
        print("no GameObject matching %r" % needle)
        return
    print("# %s — %d GO matching %r (assets root %s)" % (prefab, len(hits), needle, ASSETS))
    for fid, nm, body in hits:
        act = re.search(r"^  m_IsActive:\s*(\d+)", body, re.M)
        comps = re.findall(r"component:\s*\{fileID:\s*(\d+)\}", body)
        print("\n== %s  (GO %s, active=%s, %d comps)" % (nm, fid, act.group(1) if act else "?", len(comps)))
        for cid in comps:
            d = docs.get(cid)
            if not d:
                print("   - comp %s  (missing doc)" % cid)
                continue
            cls, chdr, cbody = d
            extra = ""
            if cls == 114:
                m = re.search(r"m_Script:\s*\{fileID:\s*(-?\d+),\s*guid:\s*([0-9a-f]{32})", cbody)
                if m:
                    p = resolve(m.group(2), None)
                    extra = " script=%s" % (p.replace(ASSETS, "Assets") if p else "guid:" + m.group(2))
            elif cls == 222:
                m = re.search(r"m_Sprite:\s*\{fileID:\s*(-?\d+),\s*guid:\s*([0-9a-f]{32})", cbody)
                if m:
                    p = resolve(m.group(2), None)
                    extra = " sprite=%s (fileID %s)" % (p.replace(ASSETS, "Assets") if p else "guid:" + m.group(2), m.group(1))
                else:
                    extra = " sprite=None"
            elif cls == 224:
                m = re.search(r"m_Font:\s*\{fileID:\s*(-?\d+),\s*guid:\s*([0-9a-f]{32})", cbody)
                txt = re.search(r"^  m_Text:\s*(.*)$", cbody, re.M)
                fs = re.search(r"m_FontSize:\s*([\d.]+)", cbody)
                if m:
                    p = resolve(m.group(2), None)
                    extra = " font=%s size=%s text=%r" % (
                        (p.replace(ASSETS, "Assets") if p else "guid:" + m.group(2)),
                        fs.group(1) if fs else "?", txt.group(1) if txt else "?")
            print("   - [%d] %s%s" % (cls, cid, extra))



if __name__ == "__main__":
    main()
