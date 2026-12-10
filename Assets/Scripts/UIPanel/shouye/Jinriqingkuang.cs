using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Jinriqingkuang : MonoBehaviour
{
    public Text lingdao;
    public Text xiajingrenshu;
    public Text chujingrenshu;

    public GameObject xiajingrenshu_count;
    public GameObject chujingrenshu_count;

    public float refushtime = 5;
    private void Start()
    {

        InitLittlePersonAni();
        StartCoroutine(RefushData());
       // ShowLittlePerson();
    }
    public void GetData() {
#if EditorTest
        //string ip = "http://8.131.240.158:8300/vrmine/vrmine/tmSafeHat/selectOutSiteCount";
        //LitJson.JsonData jsonData = new LitJson.JsonData();
        //jsonData["siteId"] = Global.siteID;
        //jsonData["warnDate"] = System.DateTime.Now.ToString("yyyy-MM-dd") ;
        //NetworkManager.Instance.GeNetPostRequest_token(jsonData.ToJson(),ip,Global.token, ShowLittlePerson);
         ShowLittlePerson( FileTool.Read(GameManager.TestdataJson));
#else 
        string ip = Global.ServerIP+Global.HttpUrlMethod["Xiajing_Chujing"];
       LitJson.JsonData jsonData = new LitJson.JsonData();
       jsonData["siteId"] = Global.siteID;
      // jsonData["warnDate"] = System.DateTime.Now.ToString("yyyy-MM-dd") ;
       NetworkManager.Instance.GeNetPostRequest(jsonData.ToJson(),ip, ShowLittlePerson);
        //ShowLittlePerson(FileTool.Read(GameManager.TestdataJson));
#endif
    }
    IEnumerator RefushData() {

        while (true)
        {
            GetData();
            yield return new WaitForSeconds(refushtime);
        }
    }
    void InitLittlePersonAni() {
        xiajingrenshu1 = xiajingrenshu_count.GetComponentsInChildren<Image>();
        chujingrenshu1 = chujingrenshu_count.GetComponentsInChildren<Image>();

        for (int i = 0; i < xiajingrenshu1.Length; i++)
        {
            xiajingrenshu1[i].gameObject.SetActive(false);
        }
        for (int i = 0; i < chujingrenshu1.Length; i++)
        {
            chujingrenshu1[i].gameObject.SetActive(false);
        }
      // string lingdaopath= FileTool.Read(GameManager.LingdaoPath);
      //  lingdao.text = lingdaopath;
    }
    Image[] xiajingrenshu1;
    Image[] chujingrenshu1;
    void ShowLittlePerson(string obj) {
        JObject keys= JToken.Parse(obj) as JObject;
        JObject data= keys.GetValue("data") as JObject;
        string xiajing1= data.GetValue("value1").ToString();
        string chujing1 = data.GetValue("value2").ToString();
        string zongrenhsu1 = data.GetValue("value3").ToString();

        xiajingrenshu.text = xiajing1;
        chujingrenshu.text = chujing1;
        float xia, chu;
        float zong = 100;
        if (float.TryParse(zongrenhsu1, out zong))
        {

        }
        if (float.TryParse(xiajing1, out xia))
        {

        }
        if (float.TryParse(chujing1, out chu))
        {

        }

        //测试数据下井50%出井30%
        float xiajing = (xia/zong)*10;
        float chujing = (chu/zong)*10;
        for (int i = 0; i < xiajingrenshu1.Length; i++)
        {
            xiajingrenshu1[i].gameObject.SetActive(false);
        }
        for (int i = 0; i < chujingrenshu1.Length; i++)
        {
            chujingrenshu1[i].gameObject.SetActive(false);
        }
        for (int i = 0; i < xiajing; i++)
        {
            xiajingrenshu1[i].gameObject.SetActive(true);
        }
        for (int i = 0; i < chujing; i++)
        {
            chujingrenshu1[i].gameObject.SetActive(true);
        }
    }
}
