using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using System;
using Newtonsoft.Json.Linq;

public class shipin_shangqiang : MonoBehaviour
{
    int index = 0;
    static int capacity = 4;
    public shipin_shangqiang_item[] shipin_Shangqiang_Items;
    public Action<shipin_shangqiang_item, string> RemoveVideo_Action;
    public Action<string> UPVideo_Action;
    Dictionary<string, JObject> array = null;
    Queue<JObject> videos = new Queue<JObject>(capacity);

    void Start()
    {
        RemoveVideo_Action = Shipinxiaqiang_method;
        UPVideo_Action = ShiPinshangqiang_method;
        for (int i = 0; i < shipin_Shangqiang_Items.Length; i++)
        {
            shipin_Shangqiang_Items[i].remove_call = RemoveVideo_Action;
        }
        //本页的视频列表默认不打开、不会请求视频数据，这里补一次请求（与安全看板 shipin_qiang 一致）
        if (DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance].Count == 0)
        {
            string ip = Global.ServerIP + Global.HttpUrlMethod["MonitoringLists"];
            VideoData data = new VideoData();
            data.siteId = Global.siteID;
            NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(data), ip, VideoCallBack);
            return;
        }
        GetData();
    }

    //视频数据回调：填进 DataManager 后再上墙
    private void VideoCallBack(string obj)
    {
        JObject data_ = JToken.Parse(obj) as JObject;
        JArray videos_array = data_.GetValue("data") as JArray;
        if (videos_array == null) return;
        var dic = DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance];
        foreach (JObject deviceModelNetData in videos_array)
        {
            string id = deviceModelNetData.GetValue("id").ToString();
            if (!dic.ContainsKey(id)) dic.Add(id, deviceModelNetData);
        }
        GetData();
    }

    public void GetData()
    {
        //获取上视频墙的视频
        array = DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance];
        //测试数据
        /*
       string data= FileTool.Read(GameManager.TestJson);
        JObject keys= JToken.Parse(data) as JObject;
        JArray array = keys.GetValue("data") as JArray;
        Dictionary<string, JObject> dictionary = new Dictionary<string, JObject>();
        foreach (JObject deviceModelNetData in array)
        {
            dictionary.Add(deviceModelNetData.GetValue("id").ToString(), deviceModelNetData);
        }
        */

        foreach (var item in array)
        {
            int onTheWall = int.Parse(item.Value.GetValue("onTheWall").ToString());
            if (onTheWall == 1)
            {
                //JObject url_ = JToken.Parse(item.Value.GetValue("videoUrl").ToString()) as JObject;
                //string video_url = url_.GetValue("u3duri").ToString();

                if (videos.Count >= capacity) return;
                index++;
                videos.Enqueue(item.Value);
            }
        }

        for (int i = 0; i < shipin_Shangqiang_Items.Length; i++)
        {
            if (videos.Count > 0)
            {
                JObject items = videos.Dequeue();
                JObject url_ = JToken.Parse(items.GetValue("videoUrl").ToString()) as JObject;
                string video_url = url_.GetValue("u3duri").ToString();
                //shipin_Shangqiang_Items[i].Video_uppath = video_url;
                shipin_Shangqiang_Items[i].video_id = items.GetValue("id").ToString();
                shipin_Shangqiang_Items[i].PlayVideo(video_url);
               
            }
        }
    }
    public List<shipin_shangqiang_item> CheckUpqiang()
    {
        List<shipin_shangqiang_item> shipin_Shangqiang_Itemss = new List<shipin_shangqiang_item>();
        for (int i = 0; i < shipin_Shangqiang_Items.Length; i++)
        {
            if (shipin_Shangqiang_Items[i].video_id == null)
            {
                shipin_Shangqiang_Itemss.Add(shipin_Shangqiang_Items[i]);
            }
        }
        return shipin_Shangqiang_Itemss;
    }
    void RemoveCallJava(string videoId)
    {
        //通知后台谁移除了
        Debug.LogError("通知后台谁移除了:" + videoId);
        string ip = Global.ServerIP + Global.HttpUrlMethod["tmVideo_Update"];
        LitJson.JsonData jsonData = new LitJson.JsonData();
        jsonData["id"] = videoId;
        jsonData["onTheWall"] = 0;
        NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(), ip, RemoveCallJavaCallback);
    }

    private void RemoveCallJavaCallback(string obj)
    {
        Debug.LogError("通知后台谁移除了:" + obj);
    }
    void Shipinxiaqiang_method(shipin_shangqiang_item shipin_Shangqiang_Item, string videoId)
    {
        //页面需要更改下墙
        if (string.IsNullOrEmpty(videoId))
        {
            TipsManager.Instance.ShowTips("此处无视频", TipType.Nomal);
            return;
        }
        JObject videoUrl = JToken.Parse(DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance][videoId].GetValue("videoUrl").ToString()) as JObject;
        string video_url = videoUrl.GetValue("u3duri").ToString();
        if (!string.IsNullOrEmpty(shipin_Shangqiang_Item.GetIsHavePath()))
        {
            index--;
            if (index <= 0)
            {
                index = 0;
            }
            shipin_Shangqiang_Item.video_uppath = null;
            shipin_Shangqiang_Item.video_id = null;
            TipsManager.Instance.ShowTips("视频下墙", TipType.Nomal);
            RemoveCallJava(videoId);
            
        }
        else
        {
            TipsManager.Instance.ShowTips("此处无视频", TipType.Nomal);
        }

    }
  
    void ShiPinshangqiang_method(string videoId)
    {

        //页面需要更改上墙
        for (int i = 0; i < shipin_Shangqiang_Items.Length; i++)
        {
            JObject videoUrl = JToken.Parse(DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance][videoId].GetValue("videoUrl").ToString()) as JObject;
            string video_url = videoUrl.GetValue("u3duri").ToString();
            //可以上墙
            if (string.IsNullOrEmpty(shipin_Shangqiang_Items[i].GetIsHavePath()) && shipin_Shangqiang_Items[i].video_id != videoId)
            {
                //JObject videoUrl = JToken.Parse( DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance][videoId].GetValue("videoUrl").ToString()) as JObject;
                //string video_url = videoUrl.GetValue("u3duri").ToString();

                TipsManager.Instance.ShowTips("视频上墙成功！", TipType.Nomal);
                index++;
                shipin_Shangqiang_Items[i].video_id = videoId;
                shipin_Shangqiang_Items[i].PlayVideo(video_url);
                //通知后台视频上墙
                VideoUpQiang(videoId);
                break;
            }
            else if (!string.IsNullOrEmpty(shipin_Shangqiang_Items[i].GetIsHavePath()) && shipin_Shangqiang_Items[i].video_id == videoId)
            {
                TipsManager.Instance.ShowTips("改视频已经上墙！", TipType.Nomal);
                break;
            }
            else
            {
                //等所有的都为空才算算算视频已满

                if (index >= capacity)
                {
                    TipsManager.Instance.ShowTips("视频墙已满！", TipType.Nomal);
                    break;
                }

            }

        }

    }
    void VideoUpQiang(string videoId)
    {
        string ip = Global.ServerIP + Global.HttpUrlMethod["tmVideo_Update"];
        LitJson.JsonData jsonData = new LitJson.JsonData();
        jsonData["id"] = videoId;
        jsonData["onTheWall"] = 1;
        NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(), ip, UPCallJavaCallback);
    }
    private void UPCallJavaCallback(string obj)
    {
        Debug.LogError("通知后台谁上墙了:" + obj);
    }
    private void OnDestroy()
    {
        RemoveVideo_Action = null;
        UPVideo_Action = null;
    }
}
