using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Env_shishizhuangtaitongji : MonoBehaviour
{
    public Text devidces_zongshu;
    public Text devidces_online;
    public Text devidces_offline;

    public Text devidces_fengsu;
    public Text devidces_yiyanghuatan;
    public Text devidces_yangqi;
    public Text devidces_fengya;
    internal void RequestData()
    {
#if EditorTest
        // string ip = "http://10.130.10.4:8300/vrmine/vrmine/zhongKaiUnderEnvironmentData/selectStatusSccounting";
        ShishizhuangtaiCallback(FileTool.Read(GameManager.ENVshishizhuangtaitongji));
#else
        string ip = Global.ServerIP + Global.HttpUrlMethod["Env_shishizhuangtaitongji"];
        string msg = $"siteId={Global.siteID}";
        NetworkManager.Instance.GeNetGetRequest(ip, msg, ShishizhuangtaiCallback);
#endif

    }

    private void ShishizhuangtaiCallback(string obj)
    {
        JObject data = JToken.Parse(obj) as JObject;
        JObject datada = data.GetValue("data") as JObject;
        string onLine= datada.GetValue("onLine").ToString() ;
        string offLine = datada.GetValue("offLine").ToString();
        string total = datada.GetValue("total").ToString();
        JObject map= JToken.Parse( datada.GetValue("map").ToString()) as JObject;

        string 氧气 =  map.GetValue("氧气").ToString(); ;
        string 一氧化碳 = map.GetValue("一氧化碳").ToString(); ;
        string 风速 = map.GetValue("风速").ToString(); ;
        string 风压 = map.GetValue("风压").ToString(); ;


        devidces_zongshu.text = total;
        devidces_online.text = onLine;
        devidces_offline.text = offLine;

        devidces_fengsu.text = 风速;
        devidces_yiyanghuatan.text = 一氧化碳;
        devidces_yangqi.text = 氧气;
        devidces_fengya.text = 风压;
    }
}
