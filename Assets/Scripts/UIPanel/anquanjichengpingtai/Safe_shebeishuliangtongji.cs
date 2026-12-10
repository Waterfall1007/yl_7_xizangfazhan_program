using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using XCharts;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
public class Safe_shebeishuliangtongji : MonoBehaviour
{
    public RingChart ring;
    public Text shuliang_txt;
    internal void RequestData()
    {
#if EditorTest
        ShuliangCallback(FileTool.Read(GameManager.Safe_zhuangtaitongji));
#else
       // string ip = "http://10.130.10.4:8300/vrmine/vrmine/decisionBoard/selectDeviceCountList?siteId=10";
        string ip = Global.ServerIP + Global.HttpUrlMethod["Safe_shuliangtongji"];
        string msg = $"siteId={Global.siteID}";
        NetworkManager.Instance.GeNetGetRequest(ip, msg, ShuliangCallback);
#endif
    }

    private void ShuliangCallback(string obj)
    {
        if (this == null) return;
        InitData();
        float zongshu = 0;
           JObject data= JToken.Parse(obj) as JObject;
        JArray array= data.GetValue("data") as JArray;

        for (int i = 0; i < array.Count; i++)
        {
           JObject item= array[i] as JObject;

            string name= item.GetValue("name").ToString();
            string value1 = item.GetValue("value1").ToString();
            float vua = 0;
            if (float.TryParse(value1, out vua))
            {

            }
            ring.AddData(0, vua,name);
            zongshu += vua;
        }
        shuliang_txt.text = zongshu.ToString();

    }
    void InitData() {
        ring.ClearData();
        shuliang_txt.text = "";

    }
}
