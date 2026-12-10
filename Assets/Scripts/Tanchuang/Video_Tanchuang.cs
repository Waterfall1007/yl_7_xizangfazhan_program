using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Video_Tanchuang : BaseTanchuang
{
    public VLCPlayerExample vLC;
    public Button fangda_bt;
    public Button shangqiang_bt;
    public string videoID;
    public string video_url;
    public Text video_name;
    public Text video_area;
    public Text video_state;
    public override void Start()
    {
        closeaction += () => { vLC.Stop(); };
        base.Start();
        fangda_bt.onClick.AddListener(Fangdavideo);

        Init();
    }


    private void Init()
    {
        videoID= dataset.GetValue("id").ToString();
        //videoName
        video_name.text = dataset.GetValue("videoName").ToString();
        string videoUrl = dataset.GetValue("videoUrl").ToString();
        JObject url_= JToken.Parse(videoUrl) as JObject;
        video_url =  url_.GetValue("u3duri").ToString();
        Debug.LogError("Video_Tanchuang:"+ video_url);
        //rtsp://admin:Admin%40123@10.130.10.21:554/streaming/channels/101
        //rtsp://admin:Admin@123@10.130.10.21:554/streaming/channels/101
        //string url = "rtsp://127.0.0.1:8554/tets";
        vLC.Open(video_url);
    }
    private void Fangdavideo()
    {
        FullScreenManager.Instance.Play(video_url);
    }
}
