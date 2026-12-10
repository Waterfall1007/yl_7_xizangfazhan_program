using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;

public class Env_baojingjiance : MonoBehaviour
{
    public GameObject item_perfab;
    public Transform paeents;

    internal void RequestData()
    {

#if EditorTest
        //string ip = "http://10.130.10.4:8300/vrmine/vrmine/zhongKaiUnderEnvironmentData/selectRealTimeAlarmList?selectType&siteId=10";
        BaojingjianceCallback(FileTool.Read(GameManager.ENV_baojingjiance));
#else

        string ip = Global.ServerIP + Global.HttpUrlMethod["Env_Baojingjiance"];
        string msg = $"selectType=2&siteId={Global.siteID}";
        NetworkManager.Instance.GeNetGetRequest(ip,msg, BaojingjianceCallback);
#endif
    }
    List<GameObject> gameObjects = new List<GameObject>();
    private void BaojingjianceCallback(string obj)
    {
        if (this == null) return;
        InitData();
        JObject data= JToken.Parse(obj) as JObject;
        JArray jArray= data.GetValue("data")as JArray ;
        for (int i = 0; i < jArray.Count; i++)
        {
            JObject item= jArray[i] as JObject;
           
            GameObject gameOc= Instantiate(item_perfab, paeents);
            gameOc.GetComponent<Env_baojingjiance_item>().GetData(item);
            gameOc.SetActive(true);
            gameObjects.Add(gameOc);
        }
    }
    private void OnDestroy()
    {
        gameObjects = null;
    }
    void InitData() {
        if (gameObjects.Count>0)
        {
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i]);
            }
            gameObjects.Clear();
        }
    
    }
}
