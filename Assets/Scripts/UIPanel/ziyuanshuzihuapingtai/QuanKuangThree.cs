using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
using System;

public class QuanKuangThree : MonoBehaviour
{
    public Text kaituo_txt_lv;
    public Text caizhun_txt_lv;
    public Text beicai_txt_lv;

    public Text kaituo_txt;
    public Text caizhun_txt;
    public Text beicai_txt;
    public Text yueleijixiaohao_txt;


    float refushtime = 10 * 60;
    void Start()
    {
        StartCoroutine(refushdata());
    }
    IEnumerator refushdata()
    {
        while (true)
        {
            GetData();
            yield return new WaitForSeconds(refushtime);
        }

    }

    private void GetData()
    {
#if EditorTest
        //string ip = "http://8.131.240.158:8300/vrmine/u3d/api/selectThirdLevelOreQuantity";
        // NetworkManager.Instance.GeNetGetRequest_token(ip, Global.token, msg, TongjiCallback);
#else
string ip = Global.ServerIP + Global.Url("QuanKuangThree", "/vrmine/u3d/api/selectThirdLevelOreQuantity");
        string msg  = $"siteId={Global.siteID}";
          NetworkManager.Instance.GeNetGetRequest(ip, msg, TongjiCallback);
#endif


    }
    Dictionary<string, JObject> pairs = new Dictionary<string, JObject>();
    private void TongjiCallback(string obj)
    {
        if (this == null) return;
        pairs.Clear();
        JObject keys = JToken.Parse(obj) as JObject;
        JArray array = keys.GetValue("data") as JArray;
        for (int i = 0; i < array.Count; i++)
        {
            JObject keys1 = array[i] as JObject;
            string geologyType = keys1.GetValue("geologyType").ToString();
            pairs.Add(geologyType, keys1);
        }

        foreach (var item in pairs)
        {
            string comporeMonthPer = item.Value.GetValue("comporeMonthPer").ToString();
            string resourceReserves = item.Value.GetValue("resourceReserves").ToString();
            if (item.Key == "备采矿量")
            {
                beicai_txt_lv.text = comporeMonthPer;
                beicai_txt.text = resourceReserves;
            }
            else if (item.Key == "开拓矿量")
            {
                kaituo_txt_lv.text = comporeMonthPer;
                kaituo_txt.text = resourceReserves;
            }
            else if (item.Key == "采准矿量")
            {
                caizhun_txt.text = resourceReserves;
                caizhun_txt_lv.text = comporeMonthPer;
            }
            else if (item.Key == "月计划采矿量")
            {
                yueleijixiaohao_txt.text = resourceReserves;
            }
        }
    }
    private void OnDestroy()
    {
        StopAllCoroutines();
    }
}
