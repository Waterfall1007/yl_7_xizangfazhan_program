using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Richanliang_shjouye : MonoBehaviour
{
    public Text txt;
    public float refushtime = 60;
    void Start()
    {
        txt.text = "0";
        //SHouye_richanliang
#if EditorTest
        Callback( FileTool.Read(Application.streamingAssetsPath+"/ÈÕ²úÁ¿.json"));
#else
        StartCoroutine(Refushdata());
#endif

    }

    IEnumerator Refushdata() {
        while (true)
        {
            Refushdadada();
            yield return new WaitForSeconds(refushtime);
        }
    
    }

    private void Refushdadada()
    {
        string ip = Global.ServerIP + Global.HttpUrlMethod["SHouye_richanliang"];
        string msg =$"siteId={Global.siteID}";
        NetworkManager.Instance.GeNetGetRequest(ip, msg,Callback);
    }

    private void Callback(string obj)
    {
        JObject keys= JToken.Parse(obj) as JObject;
        string vuale= keys.GetValue("data").ToString();
        if (!string.IsNullOrEmpty(vuale))
        {
            txt.text = keys.GetValue("data").ToString();
        }
        else
        {
            txt.text = "0";
        }
       
    }
}
