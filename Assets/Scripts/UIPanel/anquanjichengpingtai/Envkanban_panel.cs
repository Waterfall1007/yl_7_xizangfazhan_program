using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Envkanban_panel : MonoBehaviour
{
    public GameObject Item;
    public Transform parents;
    private float refushtime = 60f;
    Coroutine coroutine;

    List<GameObject> gameObjects = new List<GameObject>();
 
    void InitRefushtime() {
        float time_ = 0;
        if (float.TryParse(FileTool.Read(Application.streamingAssetsPath + "/环境看板刷新时间/环境看板刷新时间.txt"), out time_))
        {
            refushtime = time_;
        }
    }
    private void OnEnable()
    {
        InitRefushtime();
        Debug.LogError(" Debug.LogError(obj);"+refushtime);
        if (coroutine!=null)
        {
            StopCoroutine(coroutine);
            coroutine= StartCoroutine(Refushdata());
        }
        else
        {
            coroutine = StartCoroutine(Refushdata());
        }
    }
   
    private void OnDestroy()
    {
        if (gameObjects.Count > 0)
        {
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i]);
            }
            gameObjects.Clear();
        }
    }
    private void OnDisable()
    {
        if (gameObjects.Count > 0)
        {
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i]);
            }
            gameObjects.Clear();
        }
        StopCoroutine(coroutine);
        coroutine = null;
    }
    IEnumerator Refushdata() {
        while (true)
        {
            RefushDatamethod();
            yield return new WaitForSeconds(refushtime);
        }
    }
    void RefushDatamethod() {
#if EditorTest
        DaataCallback(FileTool.Read(Application.streamingAssetsPath + "/环境看板数据.json"));
#else
 string ip = Global.ServerIP + Global.HttpUrlMethod["EnvKanBan"];
         string msg = $"siteId={Global.siteID}";
         NetworkManager.Instance.GeNetGetRequest(ip,msg,DaataCallback);
#endif

        //测试
        //
    }

    private void DaataCallback(string obj)
    {
        Debug.LogError(" Debug.LogError(EnvKanBan);" + obj);
        if (gameObjects.Count>0)
        {
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i]);
            }
            gameObjects.Clear();
        }

        JObject keys= JToken.Parse(obj) as JObject;

        JObject keys1= keys.GetValue("data") as JObject;

        foreach (var item in keys1)
        {
            JArray array= keys1.GetValue(item.Key) as JArray;
            GameObject game= Instantiate(Item, parents);
            game.SetActive(true);
            game.GetComponent<Envkanban_panel_item>().GetData(array, item.Key);
            gameObjects.Add(game);
        }
    }
}
