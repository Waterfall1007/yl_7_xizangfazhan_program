using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using XCharts;
using Newtonsoft.Json.Linq;
using Newtonsoft.Json;

public class Env_baojingleixingtongji : MonoBehaviour
{
    public RingChart pieChart;
 

    internal void RequestData()
    {
#if EditorTest
        //string ip = "http://10.130.10.4:8300/vrmine/vrmine/zhongKaiUnderEnvironmentData/selectAlarmTypeList";
        //Env_Baojingleixingtongji
        BaojingtongjiCallBack(FileTool.Read(GameManager.ENVshishizhuangtaitongji));
#else
 string ip = Global.ServerIP + Global.HttpUrlMethod["Env_Baojingleixingtongji"];
        LitJson.JsonData jsonData = new LitJson.JsonData();
        jsonData["siteId"] = Global.siteID;
        NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(),ip,BaojingtongjiCallBack) ;
#endif
    }

    private void BaojingtongjiCallBack(string obj)
    {
        pieChart.ClearData();
        JObject keyValuePairs= JToken.Parse(obj ) as JObject ;
        JObject  keys= keyValuePairs.GetValue("data") as JObject;
        JObject keys1 = keys.GetValue("map") as JObject;
        foreach (var item in keys1)
        {
            pieChart.AddData(0,int.Parse (item.Value.ToString()),item.Key);
        }

    }

  
}
