using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using XCharts;
public class Person_baojingleixingtongji : MonoBehaviour
{
    public RingChart pieChart;
    public UnityEngine.UI.Text weiwancheng_txtx;
    public UnityEngine.UI.Text yiwancheng_txtx;
    void Start()
    {
        pieChart.ClearData();
        weiwancheng_txtx.text="0";
        yiwancheng_txtx.text = "0";
    }

    internal void GetData()
    {
#if EditorTest
        //string ip = "http://8.131.240.158:8300/vrmine/vrmine/tmSafeHat/selectTodayWarnCountReport";
        //LitJson.JsonData jsonData = new LitJson.JsonData();
        //jsonData["warnDate"] = System.DateTime.Now.ToString("yyyy-MM-dd");
        //NetworkManager.Instance.GeNetPostRequest_token(jsonData.ToJson(), ip, Global.token, baojingleixingtongji);
#else
 string ip = Global.ServerIP + Global.HttpUrlMethod["Person_baojingleixingtongji"];
        LitJson.JsonData jsonData = new LitJson.JsonData();
        jsonData["warnDate"] = System.DateTime.Now.ToString("yyyy-MM-dd");
        NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(), ip,  baojingleixingtongji);
#endif

       
    }

    private void baojingleixingtongji(string obj)
    {
        pieChart.ClearData();
        JObject keyValuePairs = JToken.Parse(obj) as JObject;
        JObject array = keyValuePairs.GetValue("data") as JObject;
        string isOverCount= array.GetValue  ("isOverCount").ToString();
        string notOverCount = array.GetValue("notOverCount").ToString();
        float over = 0;
        float notover = 0;
        if (float .TryParse(isOverCount,out over))
        {

        }
        if (float.TryParse(notOverCount, out notover))
        {

        }
        weiwancheng_txtx.text = notover.ToString();
        yiwancheng_txtx.text = over.ToString();
        JArray array1= array.GetValue("dataList") as JArray;
      
       for (int i = 0; i < array1.Count; i++)
       {
           JObject keys = array1[i] as JObject;
           string name_ = keys.GetValue("name").ToString();
           string value1 = keys.GetValue("value1").ToString();
           float vua = 0;
           if (float.TryParse(value1, out vua))
           {

           }
           pieChart.AddData(0, vua, name_);
       }
    }
}
