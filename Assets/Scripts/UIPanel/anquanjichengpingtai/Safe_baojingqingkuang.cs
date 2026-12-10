using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Safe_baojingqingkuang : MonoBehaviour
{
    public GameObject item;
    public Transform paernts;
    List<GameObject> games = new List<GameObject>();//所有类型的报警数据都加上



    void InitData() {
        if (games.Count>0)
        {
            for (int i = 0; i < games.Count; i++)
            {
                Destroy(games[i]);
            }
            games.Clear();
        }
    }

    internal void GetPersonData(JArray array)
    {
        //目前初始化写在这里，只有人员
      
       
    }

    internal void RequestData()
    {
       
#if EditorTest
        // string ip= "http://10.130.10.4:8300/vrmine/vrmine/decisionBoard/selectWarnDetailListCountList?date=2023-10-20&siteId=10";
        BaojingqingkuangCallback(FileTool.Read(GameManager.Safe_zhuangtaitongji));
#else

        string ip = Global.ServerIP + Global.HttpUrlMethod["Safe_baojingqingkaung"];
        string msg = $"date={DateTime.Now.ToString("yyyy-MM-dd")}&siteId={Global.siteID}";
         NetworkManager.Instance.GeNetGetRequest(ip, msg, BaojingqingkuangCallback);

#endif
    }

    private void BaojingqingkuangCallback(string v)
    {
        if (this== null) return;
        InitData();
        JObject dadat = JToken.Parse(v) as JObject;

        JArray array = dadat.GetValue("data") as JArray;
       
         for (int i = 0; i < array.Count; i++)
        {
            JObject keys = array[i] as JObject;
            GameObject game = Instantiate(item, paernts);
            game.GetComponent<Safe_baojingqingkuang_item>().GetData(keys);
            game.SetActive(true);
            // ZEBRA: rgba(45,115,225,0.24) on even rows, transparent on odd rows
            // first Image inside the row = the row background
            var img = game.GetComponentInChildren<UnityEngine.UI.Image>(true);
            if (img != null) img.color = (i % 2 == 0) ? new Color32(45, 115, 225, 61) : new Color32(0, 0, 0, 0);
            games.Add(game);
        }
    }

    private void OnDestroy()
    {
        InitData();
    }
}
