using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using System;
using UnityEngine.UI;
public class Dizhi_Receouces : MonoBehaviour
{
    float refushtime = 60 * 60;
    public Transform parent;
    public GameObject item;
    List<GameObject> gameObjects;
    void Start()
    {
        gameObjects = new List<GameObject>();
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
#if EditorTest
        //string ip = "http://8.131.240.158:8300/vrmine/u3d/api/selectGeologicalResources";
        // NetworkManager.Instance.GeNetPostRequest_token("{}",ip,Global.token, Dizhi_ReceoucesCallback);
#else
         string ip = Global.ServerIP + Global.Url("Dizhi_Receouces", "/vrmine/u3d/api/selectGeologicalResources");
        NetworkManager.Instance.GeNetPostRequest("{}", ip, Dizhi_ReceoucesCallback);
#endif

    }

    private void Dizhi_ReceoucesCallback(string obj)
    {
        if (gameObjects == null) return;
        for (int i = 0; i < gameObjects.Count; i++)
        {
            Destroy(gameObjects[i].gameObject);
        }
        gameObjects.Clear();
        JObject keys = JToken.Parse(obj) as JObject;

        JArray keys1 = keys.GetValue("data") as JArray;

        for (int i = 0; i < keys1.Count; i++)
        {
            JObject items = keys1[i] as JObject;

            GameObject game = Instantiate(item, parent);
            game.SetActive(true);
            game.GetComponent<Dizhi_Receouces_item>().GetData(items);
            gameObjects.Add(game);
        }
    }
    private void OnDestroy()
    {
        gameObjects = null;
    }
}
