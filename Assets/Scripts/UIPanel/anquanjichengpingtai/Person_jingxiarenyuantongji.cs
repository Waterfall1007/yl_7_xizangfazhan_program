using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using XCharts;
using Newtonsoft.Json.Linq;
using System;

public class Person_jingxiarenyuantongji : MonoBehaviour
{
    public List<GameObject> games = new List<GameObject>();//用来判断数据回调自己删除没删除的
    public RingChart pieChart;
    public UnityEngine.UI.Text zonmgrenshu_txtx;
    private void Start()
    {
        pieChart.ClearData();
        zonmgrenshu_txtx.text = "0";
    }
    public void GetData()
    {
#if EditorTest
        string ip = "http://8.131.240.158:8300/vrmine/vrmine/tmSafeHat/selectDeptReport";
        NetworkManager.Instance.GeNetGetRequest_token(ip, Global.token, "", Xiajingtongji);
#else
        string ip = Global.ServerIP + Global.HttpUrlMethod["Person_jingxiarenyuantongji"];
        NetworkManager.Instance.GeNetGetRequest(ip, "", Xiajingtongji);

#endif
    }

    private void Xiajingtongji(string obj)
    {
        if (games!=null)
        {
            pieChart.ClearData();
            JObject keyValuePairs = JToken.Parse(obj) as JObject;
            JArray array = keyValuePairs.GetValue("data") as JArray;
            float zongshu = 0;
            for (int i = 0; i < array.Count; i++)
            {
                JObject keys = array[i] as JObject;
                string name_ = keys.GetValue("name").ToString();
                string value1 = keys.GetValue("value1").ToString();
                float vua = 0;
                if (float.TryParse(value1, out vua))
                {

                }
                pieChart.AddData(0, vua, name_);
                zongshu += vua;
            }
            zonmgrenshu_txtx.text = zongshu.ToString();
        }
    }
    private void OnDestroy()
    {
        games = null;
    }
}
