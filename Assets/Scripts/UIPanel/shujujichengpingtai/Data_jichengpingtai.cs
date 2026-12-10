using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Data_jichengpingtai : MonoBehaviour
{
    public float RefushTime = 10f;
    void Start()
    {
       // StartCoroutine(RequestData());
    }

    private IEnumerator RequestData() {
#if EditorTest
        //string ip = "http://8.131.240.158:8300/vrmine/vrmine/decisionBoard/selectSystemDataIndex?siteId=10"; 

        // CallBack(FileTool.Read(GameManager.ENV_List)) ;

#else
        CallBack(FileTool.Read(Application.streamingAssetsPath+ "/数据集成平台.json"));
       // string ip = Global.ServerIP + Global.HttpUrlMethod["Data_jichengpingtai"];
       // string msg = $"siteId={Global.siteID}";
       // NetworkManager.Instance.GeNetGetRequest(ip,msg, CallBack);
#endif

        yield return new WaitForSeconds(RefushTime);
    }

    private void CallBack(string obj)
    {
        JObject data= JToken.Parse(obj) as JObject;
        JObject data1= data.GetValue("data") as JObject;
       // data1.GetValue("");
    }
}
