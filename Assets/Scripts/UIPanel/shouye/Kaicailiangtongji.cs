using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using XCharts;
using Newtonsoft.Json.Linq;
public class Kaicailiangtongji : MonoBehaviour
{

    public LineChart lineChart;
    public Button fangda_bt;
    private void Start()
    {
        fangda_bt.onClick.AddListener(FangdaShow);
        lineChart.ClearData();
    }

    private void FangdaShow()
    {
        //数据显示
        ChartShowManager.Instance.ChartShow(lineChart.gameObject);
    }
    public void GetData() {
        string msg = $"siteId={Global.siteID}";
#if EditorTest
        //string ip = "http://8.131.240.158" + "/vrmine/u3d/api/selectProductionStatisticalChart";
        // NetworkManager.Instance.GeNetGetRequest_token(ip,Global.token, msg,TongjiCallback);
#else
        string ip = Global.ServerIP + Global.HttpUrlMethod["Thrity_datas_Shouye"];
        NetworkManager.Instance.GeNetGetRequest(ip, msg, TongjiCallback);
#endif
    }

    private void TongjiCallback(string obj)
    {
        lineChart.ClearData();
        //Debug.LogError("首页近30天：---------"+obj);
        JObject thrity_datas= JToken.Parse(obj) as JObject;
        JArray datada = thrity_datas.GetValue("data") as JArray;
        for (int i = 0; i < datada.Count; i++)
        {
            JObject ites= datada[i] as JObject;
            string dataTime= ites.GetValue("dataTime") .ToString();
            float oreQuantity =float.Parse( ites.GetValue("oreQuantity").ToString());
            lineChart.AddXAxisData(dataTime);
            lineChart.AddData(0,oreQuantity);
        }
    }
}
