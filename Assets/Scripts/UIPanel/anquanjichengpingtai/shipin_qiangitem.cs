using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class shipin_qiangitem : MonoBehaviour
{
    public VLCPlayerExample vLC;
    public Button fangda_bt;
    public string path_video;
    void Start()
    {
        fangda_bt.onClick.AddListener(()=> {
            FullScreenManager.Instance.Play(path_video);

        });
        StartCoroutine(FitVideoScreen());
    }

    // ==== make the VLC video surface fill the item ====
    System.Collections.IEnumerator FitVideoScreen()
    {
        for (int frame = 0; frame < 180; frame++)
        {
            RectTransform s = FindDeep(transform, "screen");
            if (s != null)
            {
                // 该节点挂着 AspectRatioFitter(1.65)，会每帧按比例压回尺寸，必须先关掉
                AspectRatioFitter fit = s.GetComponent<AspectRatioFitter>();
                if (fit != null) fit.enabled = false;

                // 按"容器(Image (1))的尺寸 + 世界坐标"对齐，绕开可能为 0 的中间父节点
                RectTransform container = transform.Find("Image (1)") as RectTransform;
                s.anchorMin = new Vector2(0.5f, 0.5f);
                s.anchorMax = new Vector2(0.5f, 0.5f);
                s.pivot = new Vector2(0.5f, 0.5f);
                s.localScale = Vector3.one;
                if (container != null)
                {
                    s.sizeDelta = container.rect.size;
                    s.position = container.TransformPoint(container.rect.center);
                }
                else
                {
                    s.offsetMin = Vector2.zero;
                    s.offsetMax = Vector2.zero;
                }
                // 视频面排到最前面（画在最底层），否则会盖住右上角的全屏按钮
                s.SetAsFirstSibling();
            }
            yield return null;
        }
    }

    static RectTransform FindDeep(Transform root, string name)
    {
        for (int i = 0; i < root.childCount; i++)
        {
            Transform c = root.GetChild(i);
            if (c.name.ToLower() == name) return c as RectTransform;
            RectTransform r = FindDeep(c, name);
            if (r != null) return r;
        }
        return null;
    }
}
