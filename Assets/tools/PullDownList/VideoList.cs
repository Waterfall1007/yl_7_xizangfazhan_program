using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using System;

public class VideoList : SBList
{
    public Transform hide;

    public shipin_shangqiang shipin_Qiang;
    public float RefushTime = 60;
    public override void Awake()
    {
        base.Awake();
    }

    private void Start()
    {
        zanwushuju.SetActive(false);
        
    }
    void OnEnable() {
        StartCoroutine(RefushVideoLlist());
    }
    void OnDisable()
    {
        StopCoroutine(RefushVideoLlist());
        DestroyClose();
    }
    IEnumerator RefushVideoLlist() {
        while (true)
        {

            string list_ip = Global.ServerIP + Global.HttpUrlMethod["tmVideoList"]; ;//视频列表
            NetworkManager.Instance.GeNetGetRequest(list_ip, $"siteId={Global.siteID}", VideoListCallback);
          
            yield return new WaitForSeconds(RefushTime);
        }
    }

    private void VideoListCallback(string obj)
    {
        JObject data_ = JToken.Parse(obj) as JObject;
        JObject videos_array = data_.GetValue("data") as JObject;
        RefushList(videos_array);
    }

    private void RefushList(JObject obj)
    {
        if (obj==null) return;
        JArray landList = obj.GetValue("landList") as JArray;//地上
        JObject undergroundMap = obj.GetValue("undergroundMap") as JObject;//地下

        Dictionary<string, JArray> undergroundMaps= undergroundMap.ToObject<Dictionary<string, JArray>>();

        if (landList.Count>0|| undergroundMaps.Count>0)
        {
            DestroyClose();//清空列表
        }
        Init("地上摄像头",true);
        Init("地下摄像头", true);

        for (int i = 0; i < landList.Count; i++)
        {
            JObject item= landList[i] as JObject; 
            string videoName=  item.GetValue("videoName").ToString();
            string id = item.GetValue("id").ToString();
            GameObject game=  Init(0, videoName, id);
            ItemPanel item1= game.GetComponent<ItemPanel>();
            item1.game_sctive = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_VideoSurveillance][id];
            item1.KID = kDeviceIdentifier.SB_VideoSurveillance;
            item1.NEED_OBJ = shipin_Qiang;
        }
        int index = 0;
        foreach (KeyValuePair<string, JArray> item in undergroundMaps)
        {
            
            Init(1, item.Key,true);
           
            for (int i = 0; i < item.Value.Count; i++)
            {
                JObject itesss= item.Value[i] as JObject;
                string videoName= itesss.GetValue("videoName").ToString();
                string id = itesss.GetValue("id").ToString();
                GameObject game = Init(1, index, videoName, id);
                ItemPanel item1= game.GetComponent<ItemPanel>();
                item1.KID = kDeviceIdentifier.SB_VideoSurveillance;
                item1.game_sctive = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_VideoSurveillance][id];
                item1.NEED_OBJ = shipin_Qiang;
            }
            index++;
        }

    }
   
   
}
