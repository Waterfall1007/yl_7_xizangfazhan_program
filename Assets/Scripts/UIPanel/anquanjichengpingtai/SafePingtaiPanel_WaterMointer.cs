using Newtonsoft.Json.Linq;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class SafePingtaiPanel_WaterMointer : PanelBase
{
    public Button shouqi_bt;
    private bool shouqi_bool = true;


    public GameObject items;
    public Transform itemparent;

    
    List<GameObject> gameObjects = new List<GameObject>();


    public override void Start()
    {
        base.Start();

        shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
        shouqi_bt.onClick.AddListener(() =>
        {
            shouqi_bool = !shouqi_bool;
            if (shouqi_bool)
            {
                Show(null);
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
            }
            else
            {
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "打\n开";
                Close(null);

            }
        });

        RequesstData();


    }


    void RequesstData()
    {
        {
#if EditorTest

            WaterMointerListCallBack(FileTool.Read(GameManager.WaterMointer_List));

#else
            string ip = Global.ServerIP + Global.HttpUrlMethod["WaterMointerList"];
            LitJson.JsonData jsonData = new LitJson.JsonData();
            jsonData["siteId"] = Global.siteID;
            NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(jsonData), ip, WaterMointerListCallBack);
#endif
        }
    }
    private void WaterMointerListCallBack(string obj)
    {

        JObject data = JToken.Parse(obj) as JObject;
        JArray array = data.GetValue("data") as JArray;
        if (gameObjects.Count > 0)
        {
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i]);
            }
        }
        for (int i = 0; i < array.Count; i++)
        {
            JObject item = array[i] as JObject;
            GameObject game = Instantiate(items, itemparent);
            game.GetComponent<Env_siteinfos_item>().GetData(item);
            game.SetActive(true);
            gameObjects.Add(game);
        }
        //  itemparent.GetComponent<SetScale>().PlayFroth();
    }
}
