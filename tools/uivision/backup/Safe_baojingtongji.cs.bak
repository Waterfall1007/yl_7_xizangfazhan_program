using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using XCharts;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Safe_baojingtongji : MonoBehaviour
{
    public RingChart ringChart;
    public Text zongshu;
    void InitData()
    {
        zongshu.text = "0";
        ringChart.ClearData();
    }


    internal void RequestData()
    {
#if EditorTest
        // string ip= "http://10.130.10.4:8300/vrmine/vrmine/decisionBoard/selectWarnStatisticsCountList?date=2023-10-20&siteId=10";
        ShebeishuliangCallback(FileTool.Read(GameManager.Safe_zhuangtaitongji));
#else

        string ip = Global.ServerIP + Global.HttpUrlMethod["Safe_baojingshuliang"];
        string msg = $"date={DateTime.Now.ToString("yyyy-MM-dd")}&siteId={Global.siteID}";
         NetworkManager.Instance.GeNetGetRequest(ip, msg, ShebeishuliangCallback);

#endif
    }

    private void ShebeishuliangCallback(string v)
    {
        if (this == null) return;
        int zongshu2=0;
        InitData();
        JObject dadat = JToken.Parse(v) as JObject;

        JArray array = dadat.GetValue("data") as JArray;

        for (int i = 0; i < array.Count; i++)
        {
            JObject keys= array[i] as JObject;
            string name= keys.GetValue("name").ToString();
            string value1 = keys.GetValue("value1").ToString();

            int vua = 0;
            if (int.TryParse(value1,out vua))
            {

            }
            ringChart.AddData(0, vua, name);
            zongshu2 += vua;
        }
        zongshu.text = zongshu2.ToString();
    }


}
