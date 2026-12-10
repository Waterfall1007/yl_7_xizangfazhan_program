using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Env_siteinfos_item : MonoBehaviour
{
    public Text name_sitel;
    public Text name_area;
    public Text yujingl;

    public Image baojing_img;

    public GameObject item_perafab;
    public Transform parent;

    List<GameObject> gameObjects = new List<GameObject>();
    public Text statusText;
    public Image status_img;
    public Sprite onLineSpr;
    public Sprite offLineSpr;
    public void GetData(JObject dataad)
    {
        name_sitel.text = dataad["stationName"].ToString();
        string _onLineStatus = dataad["onLineStatus"].ToString();
        if(_onLineStatus == "0")
        {
            statusText.text = "在线";
            status_img.sprite = onLineSpr;
        }
        else
        {
            statusText.text = "离线";
            status_img.sprite = offLineSpr;

        }


    }



        public void GetData(JObject dataad,Env_siteInfos env_SiteInfos) {
        if (gameObjects.Count>0)
        {
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i]);
            }
        }

        name_sitel.text= dataad.GetValue("stationName").ToString();
        name_area.text = dataad.GetValue("middlePiece").ToString();
       // string isAlarm=  dataad.GetValue("isAlarm").ToString()=="0"?"正常": "预警";
        //if (isAlarm== "预警")
        //{
        //    baojing_img.sprite = env_SiteInfos.not_nomal;
        //}
       // yujingl.text = isAlarm;
        JArray array= dataad.GetValue("realTimeOutList") as JArray;

        for (int i = 0; i < array.Count; i++)
        {
            JObject ite= array[i] as JObject;
            GameObject game=  Instantiate(item_perafab, parent);
            game.GetComponent<Env_siteinfos_item_item>().GetData(ite);
            game.SetActive(true);
            gameObjects.Add(game);
        }
    }
    private void OnDestroy()
    {
        gameObjects = null;
    }
}
