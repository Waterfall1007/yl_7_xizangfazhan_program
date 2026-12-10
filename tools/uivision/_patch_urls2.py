"""Byte-level patch (no decode) — the project mixes GBK and UTF-8 C# files.

Adds Global.Url(key, fallback) and routes the four 资源数字化平台 data scripts through
it, so a missing ServerIP.xls entry no longer throws KeyNotFoundException and kills the
panel. Payloads are pure ASCII so the files' encodings are untouched.
"""
import sys

GLOBAL = "Assets/Scripts/Tools/Global.cs"
SCRIPTS = {
    "Assets/Scripts/UIPanel/ziyuanshuzihuapingtai/Dizhi_Receouces.cs":
        ("Dizhi_Receouces", "/vrmine/u3d/api/selectGeologicalResources"),
    "Assets/Scripts/UIPanel/ziyuanshuzihuapingtai/QuanKuangThree.cs":
        ("QuanKuangThree", "/vrmine/u3d/api/selectThirdLevelOreQuantity"),
    "Assets/Scripts/UIPanel/ziyuanshuzihuapingtai/Threezhibiao.cs":
        ("Threezhibiao", "/vrmine/u3d/api/selectThreeRateIndicators"),
    "Assets/Scripts/UIPanel/ziyuanshuzihuapingtai/Data_paizhang.cs":
        ("Data_paizhang", "/vrmine/u3d/api/selectDataLedger"),
}

ANCHOR = b"public static Dictionary<string, string> HttpUrlMethod = new Dictionary<string, string>();"

HELPER = [
    b"",
    b"    // Get an API path; fall back (and remember) when the config sheet has no such key.",
    b"    public static string Url(string key, string fallback)",
    b"    {",
    b"        string v;",
    b"        if (HttpUrlMethod.TryGetValue(key, out v) && !string.IsNullOrEmpty(v)) return v;",
    b"        HttpUrlMethod[key] = fallback;",
    b"        return fallback;",
    b"    }",
]


def newline_of(data: bytes) -> bytes:
    return b"\r\n" if b"\r\n" in data else b"\n"


def patch_global() -> None:
    data = open(GLOBAL, "rb").read()
    if b"public static string Url(string key, string fallback)" in data:
        print("Global.cs already patched")
        return
    if ANCHOR not in data:
        print("!! Global.cs anchor not found")
        sys.exit(1)
    nl = newline_of(data)
    data = data.replace(ANCHOR, ANCHOR + nl + nl.join(HELPER), 1)
    open(GLOBAL, "wb").write(data)
    print("Global.cs: Url() helper added")


def patch_script(path: str, key: str, fallback: str) -> None:
    data = open(path, "rb").read()
    name = path.split("/")[-1]
    if b"Global.Url(" in data:
        print(name, "already patched")
        return
    old = b'Global.HttpUrlMethod["' + key.encode() + b'"]'
    if old not in data:
        print("!!", name, "pattern not found")
        return
    new = b'Global.Url("' + key.encode() + b'", "' + fallback.encode() + b'")'
    data = data.replace(old, new, 1)
    open(path, "wb").write(data)
    print(f"{name}: patched -> Global.Url(\"{key}\", \"{fallback}\")")


patch_global()
for p, (k, f) in SCRIPTS.items():
    patch_script(p, k, f)
