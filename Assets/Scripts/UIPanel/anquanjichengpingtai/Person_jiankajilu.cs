using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Person_jiankajilu : MonoBehaviour
{
    public Transform parent;
    public GameObject item_perfab;
    List<GameObject> games = new List<GameObject>();
    void Start()
    {
        InitData();
       
    }

    void InitData()
    {
       
            if (games.Count > 0)
            {
                for (int i = 0; i < games.Count; i++)
                {
                    Destroy(games[i].gameObject);
                }
                games.Clear();
            }
       
    }

    internal void GetData()
    {
        LitJson.JsonData jsonData = new LitJson.JsonData();
        jsonData["siteId"] = Global.siteID;
        // jsonData["dataTime"] = "2023-09-05";
        jsonData["dataTime"] = System.DateTime.Now.ToString("yyyy-MM-dd");
#if EditorTest
       // string ip = "http://8.131.240.158:8300/vrmine/vrmine/xzGateDataDetail/selectList";//Person_jiankajilu
       // NetworkManager.Instance.GeNetPostRequest_token(jsonData.ToJson(), ip, Global.token, Jiankajilu);
#else
 string ip = Global.ServerIP + Global.HttpUrlMethod["Person_jiankajilu"];
  NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(), ip,  Jiankajilu);
#endif
       
    }

    private void Jiankajilu(string obj)
    {
        if (games != null)
        {
            InitData();
            JObject keyValuePairs = JToken.Parse(obj) as JObject;
            JArray array = keyValuePairs.GetValue("data") as JArray;
            for (int i = 0; i < array.Count; i++)
            {
                JObject keys = array[i] as JObject;
                GameObject game = Instantiate(item_perfab, parent);
                game.GetComponent<Person_jiankajilu_item>().GetData(keys);
                game.SetActive(true);
                games.Add(game);
            }
        }
    }
    private void OnDestroy()
    {
        games = null;
    }
}
