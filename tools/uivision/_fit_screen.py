"""让 VLC 的视频画面（screen）铺满列表项里的白容器。

现象：运行时 VLC 插件在 videoitem/Image (1)/VLC Player Example(canvas)/ 下生成一个
screen 节点，尺寸是插件自己的默认值（约 165x100，16:9），所以画面只有容器的一半大。
screen 不在 prefab 里，只能运行时改。

做法：shipin_qiangitem.Start() 里起一个协程，在头 3 秒内反复查找名为 screen 的后代，
把它的锚点改成 stretch、offset 归零、缩放归一 —— VLC 有时会在视频起播时再设一次尺寸，
所以持续压几秒。

文件是 GBK；新增代码全部 ASCII。
"""
PATH = "Assets/Scripts/UIPanel/anquanchengpingtai/shipin_qiangitem.cs"
if not __import__("os").path.exists(PATH):
    import glob
    cand = glob.glob("Assets/**/shipin_qiangitem.cs", recursive=True)
    PATH = cand[0]

raw = open(PATH, "rb").read()
if b"FitVideoScreen" in raw:
    print("already patched")
    raise SystemExit(0)
enc = "utf-8"
try:
    raw.decode("utf-8")
except UnicodeDecodeError:
    enc = "gbk"

nl = b"\r\n" if b"\r\n" in raw else b"\n"

BODY = nl.join([
    b"",
    b"    // ==== make the VLC video surface fill the item ====",
    b"    void Start()",
    b"    {",
    b"        fangda_bt.onClick.AddListener(() => { FullScreenManager.Instance.Play(path_video); });",
    b"        StartCoroutine(FitVideoScreen());",
    b"    }",
    b"",
    b"    System.Collections.IEnumerator FitVideoScreen()",
    b"    {",
    b"        for (int frame = 0; frame < 180; frame++)",
    b"        {",
    b'            RectTransform s = FindDeep(transform, "screen");',
    b"            if (s != null)",
    b"            {",
    b"                s.anchorMin = Vector2.zero;",
    b"                s.anchorMax = Vector2.one;",
    b"                s.offsetMin = Vector2.zero;",
    b"                s.offsetMax = Vector2.zero;",
    b"                s.localScale = Vector3.one;",
    b"            }",
    b"            yield return null;",
    b"        }",
    b"    }",
    b"",
    b"    static RectTransform FindDeep(Transform root, string name)",
    b"    {",
    b"        for (int i = 0; i < root.childCount; i++)",
    b"        {",
    b"            Transform c = root.GetChild(i);",
    b"            if (c.name.ToLower() == name) return c as RectTransform;",
    b"            RectTransform r = FindDeep(c, name);",
    b"            if (r != null) return r;",
    b"        }",
    b"        return null;",
    b"    }",
    b"",
])

# 替换原来的 Start()
old_start = nl.join([
    b"    void Start()",
    b"    {",
    b"        fangda_bt.onClick.AddListener(()=> {",
    b"            FullScreenManager.Instance.Play(path_video);",
    b"",
    b"        });",
    b"    }",
])
if old_start in raw:
    raw = raw.replace(old_start, BODY.lstrip(nl), 1)
    print("替换原 Start()")
else:
    # 兜底：在类的最后一个 } 之前追加
    idx = raw.rfind(b"}")
    raw = raw[:idx] + BODY + raw[idx:]
    print("!! 原 Start() 未精确匹配，改为追加（可能与已有 Start 冲突，请检查）")

open(PATH, "wb").write(raw)
text = raw.decode(enc, errors="replace")
print(f"{PATH}  ({enc})")
print(f"braces {text.count('{')}/{text.count('}')}  parens {text.count('(')}/{text.count(')')}")
print(text)
