using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
using System;

public class Kaicaiwanchengqingkuang : MonoBehaviour
{
    public Image qushi_img;
    public Sprite zengzhang;
    public Sprite xiajiang;

    public Text jiahua_;
    public Text shengchan_;
    public Text jiaoshangnian_;
    public Text wanchenglv;

    public int dangnian_dangyue;//0当年1当月

    float refushtime = 60 * 60;
    void Start()
    {
        StartCoroutine(Refushdata());
    }

    IEnumerator Refushdata()
    {
        while (true)
        {
            GetData();
            yield return new WaitForSeconds(refushtime);
        }
    }
    public void GetData()
    {
        string msg = "";
        if (dangnian_dangyue == 0)
            msg = $"planType={1}&siteId={Global.siteID}";
        else
            msg = $"planType={2}&siteId={Global.siteID}";

#if EditorTest
        //string ip = "http://8.131.240.158:8300/vrmine/u3d/api/selectMiningCompletionStatus";
        // NetworkManager.Instance.GeNetGetRequest_token(ip, Global.token, msg, Kaicaiwancheng);
#else
string ip = Global.ServerIP + Global.HttpUrlMethod["Kaicaiwanchengqingkuang"];
      
        NetworkManager.Instance.GeNetGetRequest(ip, msg, Kaicaiwancheng);
#endif


    }

    private void Kaicaiwancheng(string obj)
    {
        if (this.gameObject == null) return;
        Debug.LogError("Kaicaiwanchengqingkuang:" + obj);
        JObject keys = JToken.Parse(obj) as JObject;

        JObject keys1 = keys.GetValue("data") as JObject;

        string value1 = keys1.GetValue("value1").ToString();
        string value2 = keys1.GetValue("value2").ToString();
        string value3 = keys1.GetValue("value3").ToString();
        string value4 = keys1.GetValue("value4").ToString();
        //+178.454吨
        string vv4 = value4.Remove(value4.Length - 1, 1);
        float v4 = 0;
        if (float.TryParse(vv4, out v4))
        {
            if (v4 > 0)
            {
                qushi_img.sprite = zengzhang;
            }
            else
            {
                qushi_img.sprite = xiajiang;
            }
        }
        jiahua_.text = value1;
        shengchan_.text = value2;
        wanchenglv.text = value3;

        jiaoshangnian_.text = Mathf.Abs(v4).ToString("0.00") + "吨";

    }
}
