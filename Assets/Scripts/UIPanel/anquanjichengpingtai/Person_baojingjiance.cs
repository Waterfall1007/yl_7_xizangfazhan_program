using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Person_baojingjiance : MonoBehaviour
{
    public Transform parent;
    public GameObject item_perfab;
    List<GameObject> games = new List<GameObject>();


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
    public void GetData()
    {
        LitJson.JsonData jsonData = new LitJson.JsonData();
        jsonData["warnDate"] = System.DateTime.Now.ToString("yyyy-MM-dd");
#if EditorTest
       // string ip = "http://8.131.240.158:8300/vrmine/tmSafeHat/selectPersonWarnList";
       // NetworkManager.Instance.GeNetPostRequest_token(jsonData.ToJson(), ip, Global.token, Baojingjiance);
#else
  string ip = Global.ServerIP+Global.HttpUrlMethod["Person_baojingjiance"];
    NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(), ip, Baojingjiance);
#endif


    }

    private void Baojingjiance(string obj)
    {
        if (games!=null)
        {
            InitData();
            JObject keyValuePairs = JToken.Parse(obj) as JObject;
            JArray array = keyValuePairs.GetValue("data") as JArray;
            if (array != null)
            {
                for (int i = 0; i < array.Count; i++)
                {
                    JObject keys = array[i] as JObject;
                    GameObject game = Instantiate(item_perfab, parent);
                    game.GetComponent<Person_baojingjiance_item>().GetData(keys);
                    game.SetActive(true);
                    games.Add(game);
                }
            }
        }
    }
    private void OnDestroy()
    {
        games = null;
    }
}
