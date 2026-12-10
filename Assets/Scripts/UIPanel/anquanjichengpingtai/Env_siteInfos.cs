using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using System;

public class Env_siteInfos : MonoBehaviour
{
    public GameObject items;
    public Transform itemparent;

    public Sprite nomal;
    public Sprite not_nomal;
    List<GameObject> gameObjects = new List<GameObject>();
  
    internal void RequesstData()
    {
#if EditorTest
        //string ip = "http://10.130.10.4:8300/vrmine/vrmine/zhongKaiUnderEnvironmentData/selectStationInformation?siteId=10";
        SiteStationCallback(FileTool.Read(GameManager.ENV_siteListInfos));
#else

 string ip = Global.ServerIP + Global.HttpUrlMethod["Env_siteStation"];
        string msg = $"siteId={Global.siteID}";
        NetworkManager.Instance.GeNetGetRequest(ip, msg, SiteStationCallback);
#endif
    }

    private void SiteStationCallback(string obj)
    {

        JObject data= JToken.Parse(obj) as JObject;
        JArray array= data.GetValue("data") as JArray;
        if (gameObjects.Count>0)
        {
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i]);
            }
        }
        for (int i = 0; i < array.Count; i++)
        {
             JObject item= array[i] as JObject;
             GameObject game=  Instantiate(items, itemparent);
            game.GetComponent<Env_siteinfos_item>().GetData(item,this);
            game.SetActive(true);
            gameObjects.Add(game);
        }
      //  itemparent.GetComponent<SetScale>().PlayFroth();
    }
}
public struct site_env {
    public JObject data;
    public GameObject game1;
}
