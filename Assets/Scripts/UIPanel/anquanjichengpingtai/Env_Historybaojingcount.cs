using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using XCharts;
using UnityEngine.UI;
public class Env_Historybaojingcount : MonoBehaviour
{
    public LineChart lineChart;
    public Button fangda_bt;
    private void Start()
    {
        fangda_bt.onClick.AddListener(FangdaMethod);
    }

    private void FangdaMethod()
    {
        ChartShowManager.Instance.ChartShow(lineChart.gameObject);
    }

    void InitData() {
        lineChart.ClearData();
    }

  

    internal void RequestData()
    {
#if EditorTest
        //string ip = "http://10.130.10.4:8300/vrmine/vrmine/zhongKaiUnderEnvironmentData/selectHistoryAlarmList";
        ENV_BaojingCallback(FileTool.Read(GameManager.ENVHistorybaojing)) ;

#else
 string ip = Global.ServerIP + Global.HttpUrlMethod["Env_Historybaojing"];
        string msg = $"selectType={ 2}&siteId={Global.siteID}";//2ÊÇµØÏÂ
        NetworkManager.Instance.GeNetGetRequest(ip, msg, ENV_BaojingCallback);
#endif
    }

    private void ENV_BaojingCallback(string obj)
    {
        InitData();
        JObject dadat = JToken.Parse(obj) as JObject;
        JArray array = dadat.GetValue("data") as JArray;
        for (int i = 0; i < array.Count; i++) {
            JObject data = array[i] as JObject;
            string name = data.GetValue("name").ToString();
            string value1 = data.GetValue("value1").ToString();

            lineChart.AddXAxisData(name);
            lineChart.AddData(0,int.Parse(value1));
        }

    }
}
