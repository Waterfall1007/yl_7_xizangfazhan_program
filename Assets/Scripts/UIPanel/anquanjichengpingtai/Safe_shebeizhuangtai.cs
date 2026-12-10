using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using XCharts;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
public class Safe_shebeizhuangtai : MonoBehaviour
{
    public BarChart barChart;
    public Text zaixian;
    public Text lixianl;
    public Text guzhang;

    public Button fangda_bt;
    void Start()
    {
        fangda_bt.onClick.AddListener(FangdaMetrhod);
    }

    private void FangdaMetrhod()
    {
        ChartShowManager.Instance.ChartShow(barChart.gameObject);
    }

    internal void RequestData()
    {
#if EditorTest
        // string ip= http://10.130.10.4:8300/vrmine/vrmine/decisionBoard/selectDeviceOnLineCountList?siteId=10
        ShebeizhuangtaiCallback(FileTool.Read(GameManager.Safe_zhuangtaitongji));
#else

         string ip = Global.ServerIP + Global.HttpUrlMethod["Safe_zhuangtaitongji"];
         string msg = $"siteId={Global.siteID}";
         NetworkManager.Instance.GeNetGetRequest(ip, msg, ShebeizhuangtaiCallback);
        
#endif


    }

    private void ShebeizhuangtaiCallback(string obj)
    {
        InitData();
        JObject data = JToken.Parse(obj) as JObject;
        JArray array = data.GetValue("data") as JArray;
        float zongshu_online=0, zongshu_outline=0, zongshu_guzhang=0;
        for (int i = 0; i < array.Count; i++)
        {
            JObject item = array[i] as JObject;

            string name = item.GetValue("name").ToString();
            string online = item.GetValue("value1").ToString();
            string outline = item.GetValue("value2").ToString();
            string guzhang = item.GetValue("value3").ToString();
            float onlinevua,outlinevua,guzhangvua = 0;
            if (float.TryParse(online, out onlinevua))
            {

            }
            if (float.TryParse(outline, out outlinevua))
            {

            }
            if (float.TryParse(guzhang, out guzhangvua))
            {

            }
            barChart.AddXAxisData(name);
            barChart.AddData("ÔÚÏß", onlinevua);
            barChart.AddData("ÀëÏß", outlinevua);
            barChart.AddData("¹ÊÕÏ", guzhangvua);
            zongshu_online += onlinevua ;
            zongshu_outline += outlinevua;
            zongshu_guzhang += guzhangvua;
        }

        zaixian.text = zongshu_online.ToString();
        lixianl.text = zongshu_outline.ToString();
        guzhang.text = zongshu_guzhang.ToString();
    }

    void InitData() {
        barChart.ClearData();
        zaixian.text="";
        lixianl.text = "";
        guzhang.text = "";
    }
}
