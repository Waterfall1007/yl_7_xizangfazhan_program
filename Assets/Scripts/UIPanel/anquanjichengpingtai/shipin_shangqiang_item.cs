using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class shipin_shangqiang_item : MonoBehaviour
{
    //public VLCPlayerExample vLC;
    public GameObject vlc;
    public Button fangda_bt;
    public Button yichu_bt;
    public Action<shipin_shangqiang_item,string> remove_call;
    public string video_uppath;
    public string video_id;

    public GameObject perfab_vlc;

    void Start()
    {
        fangda_bt.onClick.AddListener(FangDaVideo);
        yichu_bt.onClick.AddListener(Removevideo_New);
        StartCoroutine(FitVideoScreen());

    }

    // ==== 让 VLC 画面填满 item（与安全看板 shipin_qiangitem 一致；改为重挂父节点更稳）====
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

    private void FangDaVideo()
    {
        if (this.video_uppath == null) return;
        FullScreenManager.Instance.Play(video_uppath);
    }

    public void PlayVideo(string video_uppah) {
        this.video_uppath = video_uppah;
        vlc.GetComponent<VLCPlayerExample>().Open(video_uppath);

    }
    public void RemoveVideo() {
        //this.Video_uppath = null;
       //vLC.path = null;
       //vLC.Stop();

        remove_call.Invoke( this,video_id);
    }

    public string GetIsHavePath() {

        return this.video_uppath;
    }

    public void Removevideo_New() {
       
       GameObject new_vlc= Instantiate(perfab_vlc, vlc.transform.parent);
        new_vlc.SetActive(true);
        Destroy(vlc);
        vlc = new_vlc;
        remove_call.Invoke(this, video_id);
    }
}
