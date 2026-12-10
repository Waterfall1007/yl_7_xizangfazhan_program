using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
using System;

public class Threezhibiao : MonoBehaviour
{
    public Text kaicaihuishou_sheji;
    public Text xuankuanghuishou_sheji;
    public Text zonghelityong_sheji;

    public Text  kaicaihuishou_shiji;
    public Text xuankuanghuishou_shiji;
    public Text zonghelityong_shiji;

    public Image kaicai_img;
    public Image xuankaung_img;
    public Image zonghe_img;

    public Sprite sheng;
    public Sprite jiang;
    public float refushtime = 10 * 60;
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

    private void GetData()
    {

#if EditorTest
       // string ip = "http://8.131.240.158:8300/vrmine/u3d/api/selectThreeRateIndicators";
       // LitJson.JsonData jsonData = new LitJson.JsonData();
       // jsonData["status"] = 1;
       // NetworkManager.Instance.GeNetPostRequest_token(jsonData.ToJson(), ip, Global.token, Threelvcallback);
#else
        string ip = Global.ServerIP + Global.Url("Threezhibiao", "/vrmine/u3d/api/selectThreeRateIndicators");
        LitJson.JsonData jsonData = new LitJson.JsonData();
        jsonData["status"] = 1;
       NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(), ip,  Threelvcallback);
#endif
    }

    private void Threelvcallback(string obj)
    {
        if (this == null) return;
        JObject keys= JToken.Parse(obj) as JObject;
        JArray keys1 = keys.GetValue("data") as JArray;
        if (keys1.Count <= 0) return;
        JObject keys2= keys1[0] as JObject;

        string rateV1= keys2.GetValue("rateV1").ToString();
        string rateV2 = keys2.GetValue("rateV2").ToString();
        string rateV3 = keys2.GetValue("rateV3").ToString();

        string rateV4 = keys2.GetValue("rateV4").ToString();
        string rateV5 = keys2.GetValue("rateV5").ToString();
        string rateV6 = keys2.GetValue("rateV6").ToString();

        kaicaihuishou_sheji.text=rateV1;
        xuankuanghuishou_sheji.text=rateV2;
        zonghelityong_sheji.text=rateV3;

        kaicaihuishou_shiji.text=rateV4;
        xuankuanghuishou_shiji.text=rateV5;
        zonghelityong_shiji.text=rateV6;

        if (float.Parse(rateV4)>=float.Parse(rateV1))
        {
            kaicai_img.sprite = sheng;
        }
        else
        {
            kaicai_img.sprite = jiang;
        }
        if (float.Parse(rateV5) >= float.Parse(rateV2))
        {
            xuankaung_img.sprite = sheng;
        }
        else
        {
            xuankaung_img.sprite = jiang;
        }
        if (float.Parse(rateV6) >= float.Parse(rateV3))
        {
            zonghe_img.sprite = sheng;
        }
        else
        {
            zonghe_img.sprite = jiang;
        }
    }
}
