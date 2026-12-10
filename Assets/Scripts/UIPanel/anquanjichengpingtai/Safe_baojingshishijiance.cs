using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Safe_baojingshishijiance : MonoBehaviour
{
    public List<Safe_baojingshishijiance_item> safe_Baojingshishijiance_Items;
    public Sprite[] sprites;//0正常1报警
  
    internal void GetPersonData(JArray array)
    {
        //人员有报警
        if (array.Count>0)
        {
            safe_Baojingshishijiance_Items[0].change_image.sprite = sprites[1];
            safe_Baojingshishijiance_Items[0].baojingshuliang.text = array.Count.ToString();
        }
        else
        {
            safe_Baojingshishijiance_Items[0].change_image.sprite = sprites[0];
        }
    }

    internal void RequestData()
    {
#if EditorTest
        //string ip = "http://10.130.10.4:8300/vrmine/vrmine/decisionBoard/selectWarnDataCountList?date=2023-10-23&siteId=10";
        BaojingshishijianceCallback(FileTool.Read(GameManager.Safe_shishijiance));
#else
        string ip = Global.ServerIP + Global.HttpUrlMethod["Safe_baojingshishijiance"];
        string msg= $"date={DateTime.Now.ToString("yyyy-MM-dd")}&siteId={Global.siteID}";
        NetworkManager.Instance.GeNetGetRequest(ip, msg, BaojingshishijianceCallback);
#endif
    }

    private void BaojingshishijianceCallback(string v)
    {
        JObject dadat = JToken.Parse(v) as JObject;
        JArray array = dadat.GetValue("data") as JArray;
        for (int i = 0; i < array.Count; i++)
        {
            JObject data= array[i] as JObject;
            string name=  data.GetValue("name").ToString();
            string value1 = data.GetValue("value1").ToString();
            if (int .Parse(value1)>0)
            {
                switch (name)
                {
                    case "人员定位":
                        safe_Baojingshishijiance_Items[0].change_image.sprite = sprites[1];
                        safe_Baojingshishijiance_Items[0].baojingshuliang.text = value1;
                        break;
                    case "一氧化碳":
                        safe_Baojingshishijiance_Items[1].change_image.sprite = sprites[1];
                        safe_Baojingshishijiance_Items[1].baojingshuliang.text = value1;
                        break;
                    case "二氧化氮":
                        safe_Baojingshishijiance_Items[2].change_image.sprite = sprites[1];
                        safe_Baojingshishijiance_Items[2].baojingshuliang.text = value1;
                        break;
                    case "风速":
                        safe_Baojingshishijiance_Items[3].change_image.sprite = sprites[1];
                        safe_Baojingshishijiance_Items[3].baojingshuliang.text = value1;
                        break;
                }
            }
        }
    }
}
