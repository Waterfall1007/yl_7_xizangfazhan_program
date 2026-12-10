using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using XCharts;
using Newtonsoft.Json.Linq;
public class shipin_shebeizhuangtaitongji : MonoBehaviour
{
    public Text zaixian_;
    public RingChart ringChart;
    public float refushTime = 60f;
    string ip = "http://8.131.240.158:8300/vrmine/vrmine/tmVideo/selectListGroupByCameraType?siteId=10";
    void Start()
    {
        ringChart.ClearData();
        StartCoroutine(RefushData());
    }
  
    IEnumerator RefushData() {

#if EditorTest

#else
 string ip = Global.ServerIP + Global.HttpUrlMethod["Shipin_shebeishuliangtongji"];
        string msg = $"siteId={Global.siteID}";
        NetworkManager.Instance.GeNetGetRequest(ip,msg,ShuliangCallback);
     
#endif
        yield return new WaitForSeconds(refushTime);
    }

    private void ShuliangCallback(string obj)
    {
        if (this == null) return;
        ringChart.ClearData();
        JObject data= JToken.Parse(obj) as JObject;
        JObject data1= data.GetValue("data") as JObject;
        int zongshucount = 0;
        foreach (var item in data1)
        {
            string name1=  item.Key;
            string count = item.Value.ToString();
            int cou= int.Parse(count);
            ringChart.AddData(0, cou, name1);
            zongshucount += cou;
        }
        zaixian_.text = zongshucount.ToString();
    }

    private void OnDestroy()
    {
        StopAllCoroutines();
    }
}
