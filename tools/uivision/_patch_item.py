# -*- coding: utf-8 -*-
"""把 shipin_shangqiang_item.cs 的 FitVideoScreen 改成「重挂父节点」版本。

原因：VLC 实例的根节点是普通 Transform，其子节点 Screen 的 RectTransform 会被
当成 Canvas 根级元素定位（尺寸巨大），仅改 sizeDelta/position 不稳；重挂到
Image (1) 下后按局部坐标铺满才可靠。
"""
import io

P = r'Assets\Scripts\UIPanel\anquanjichengpingtai\shipin_shangqiang_item.cs'

NEW = '''    // ==== 让 VLC 画面填满 item（与安全看板 shipin_qiangitem 一致；改为重挂父节点更稳）====
    System.Collections.IEnumerator FitVideoScreen()
    {
        bool logged = false;
        for (int frame = 0; frame < 180; frame++)
        {
            RectTransform s = FindDeep(transform, "screen");
            RectTransform container = transform.Find("Image (1)") as RectTransform;
            if (s != null && container != null)
            {
                AspectRatioFitter fit = s.GetComponent<AspectRatioFitter>();
                if (fit != null) fit.enabled = false;
                // Screen 的父节点是普通 Transform，它的 RectTransform 会按 Canvas 定位（尺寸巨大）
                // 必须重挂到 Image (1) 下，才会按 item 的局部坐标铺满
                if (s.parent != container)
                {
                    s.SetParent(container, false);
                    if (!logged) { logged = true; Debug.Log("[视频监控] VLC 画面已重挂到 " + name + "/Image (1)"); }
                }
                s.anchorMin = Vector2.zero;
                s.anchorMax = Vector2.one;
                s.pivot = new Vector2(0.5f, 0.5f);
                s.offsetMin = Vector2.zero;
                s.offsetMax = Vector2.zero;
                s.localScale = Vector3.one;
                s.localRotation = Quaternion.identity;
                s.SetAsFirstSibling();
            }
            yield return null;
        }
    }

    static RectTransform FindDeep'''

t = io.open(P, encoding='utf-8', newline='').read()
marker = '    // ==== make the VLC'
tail_marker = '    static RectTransform FindDeep'
assert marker in t and tail_marker in t, 'marker not found'
head, rest = t.split(marker, 1)
tail = rest.split(tail_marker, 1)[1]
out = head + NEW + tail
io.open(P, 'w', encoding='utf-8', newline='').write(out)
print('written %d chars (was %d)' % (len(out), len(t)))
