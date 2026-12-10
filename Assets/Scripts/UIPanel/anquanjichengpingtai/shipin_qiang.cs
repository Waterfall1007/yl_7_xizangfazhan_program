using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using System;

public class shipin_qiang : MonoBehaviour
{
    public Transform vldeos;
    public Queue<shipin_qiangitem> shipin_Qiangitems=new Queue<shipin_qiangitem>();
    Dictionary<string, JObject> array = null;

    public float refushtime = 5 * 60;
    void Start()
    {
        shipin_qiangitem [] shipin_Qiangitemss= vldeos.GetComponentsInChildren<shipin_qiangitem>();
        for (int i = 0; i < shipin_Qiangitemss.Length; i++)
        {
            shipin_Qiangitems.Enqueue(shipin_Qiangitemss[i]);
        }
        array = DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance];
        //当视频列表没有的时候
        //这地方改过逻辑，不是一开始就请求的数据的了需要改一下array的count为0的时候请求一下数据，因为安全看板需要视频墙

        if (array.Count>0) Getdata();
        else
        {
            //请求一下视频数据然后放到DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance]里面
            string ip = Global.ServerIP + Global.HttpUrlMethod["MonitoringLists"];
            VideoData data = new VideoData();
            data.siteId = Global.siteID;
            NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(data), ip, VideoCallBack);
        }

    }

    private void VideoCallBack(string obj)
    {
        JObject data_ = JToken.Parse(obj) as JObject;
        JArray videos_array = data_.GetValue("data") as JArray;
        if (videos_array == null) return;
        Dictionary<string, JObject> dictionary = new Dictionary<string, JObject>();

        foreach (JObject deviceModelNetData in videos_array)
        {
            dictionary.Add(deviceModelNetData.GetValue("id").ToString(), deviceModelNetData);
        }
        foreach (KeyValuePair<string, JObject> DeviceModelNetData in dictionary) {

            if (DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance].ContainsKey(DeviceModelNetData.Key)) {

                DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance].Add(DeviceModelNetData.Value.GetValue("id").ToString(), DeviceModelNetData.Value);
            }
        }
        array = DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance];
        Getdata();
    }

    void Getdata() {

        //从datamanager拿数据
        foreach (var item in array)
        {
            int onTheWall= int.Parse( item.Value.GetValue("onTheWall").ToString());
            if (onTheWall==1)
            {
                //说明上墙的视频
                JObject url_ = JToken.Parse(item.Value.GetValue("videoUrl").ToString()) as JObject;
                string video_url = url_.GetValue("u3duri").ToString();
                if (shipin_Qiangitems.Count <= 0) return;
                shipin_qiangitem shipin_ = shipin_Qiangitems.Dequeue();
                shipin_.path_video = video_url;
                shipin_.vLC.Open(shipin_.path_video);
            }
        }
    }
   
}
