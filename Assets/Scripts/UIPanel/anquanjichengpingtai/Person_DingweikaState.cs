using Newtonsoft.Json.Linq;
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Person_DingweikaState : MonoBehaviour
{
    public Transform parent;
    public GameObject item_perfab;
    List<GameObject> games = new List<GameObject>();


    public Text totalCount_Txt;
    public Text onLineCount_Txt;
    public Text outLineCount_Txt;

    public string testJson;


    private void Start()
    {
//#if UNITY_EDITOR
//        DingweikaState(testJson);
//#else
        InitData();
//#endif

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
    public void GetData() {
#if EditorTest
        string ip = "http://8.131.240.158:8300/vrmine/vrmine/tmSafeHat/selectPersonOnLineCountReport";
        NetworkManager.Instance.GeNetGetRequest_token(ip, Global.token, "", DingweikaState);
#else
string ip = Global.ServerIP + Global.HttpUrlMethod["DingweikaState"];
     
        NetworkManager.Instance.GeNetGetRequest(ip,  "", DingweikaState);
#endif
        //

    }

    private void DingweikaState(string obj)
    {
        if (games!=null)
        {
            InitData();
            JObject keyValuePairs = JToken.Parse(obj) as JObject;
            JObject array = keyValuePairs.GetValue("data") as JObject;
            string totalCount = array.GetValue("totalCount").ToString();
            string onLineCount = array.GetValue("onLineCount").ToString();
            string outLineCount = array.GetValue("outLineCount").ToString();

            totalCount_Txt.text = totalCount;
            onLineCount_Txt.text = onLineCount;
            outLineCount_Txt.text = outLineCount;

            JArray dataList = array.GetValue("dataList") as JArray;

            for (int i = 0; i < dataList.Count; i++)
            {
                JObject keys = dataList[i] as JObject;
                GameObject game = Instantiate(item_perfab, parent);
                game.GetComponent<Person_dingweika_item>().GetData(keys);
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
