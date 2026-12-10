using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using System;
using UnityEngine.UI;
public class Data_paizhang : MonoBehaviour
{
    public Button kaituo;
    public Button caizhun;
    public Button beicai;
    float refushtime = 60 * 60;


    public Transform parent;
    public GameObject item;
    public Image cardRow;
    public Sprite[] cardStates;
    List<GameObject> gameObjects;
   private int indexx = 0;
    void SetCardState(int i)
    {
        if (cardRow == null || cardStates == null) return;
        if (i < 0 || i >= cardStates.Length) return;
        if (cardStates[i] == null) return;
        cardRow.sprite = cardStates[i];
    }
    void Start()
    {
        gameObjects = new List<GameObject>();
        kaituo.onClick.AddListener(() =>
        {
            indexx = 0;
            SetCardState(0);
            Debug.LogError(indexx);
            InitData(array);
        });
        caizhun.onClick.AddListener(() =>
        {
            indexx = 1;
            SetCardState(1);
            InitData(array1);
        });
        beicai.onClick.AddListener(() =>
        {
            indexx = 2;
            SetCardState(2);
            InitData(array2);
        });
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
    public void GetData() {

#if EditorTest
        //string ip = "http://8.131.240.158:8300/vrmine/u3d/api/selectDataLedger";
        //NetworkManager.Instance.GeNetPostRequest_token("{}",ip,Global.token, Data_paizhangCallback);
        Data_paizhangCallback(FileTool.Read(Application.streamingAssetsPath+"/测试数据台账.json"));
#else
       string ip = Global.ServerIP + Global.Url("Data_paizhang", "/vrmine/u3d/api/selectDataLedger");
        NetworkManager.Instance.GeNetPostRequest("{}", ip, Data_paizhangCallback);
#endif
    }
    JArray array = null;
    JArray array1 = null;
    JArray array2 = null;
    private void Data_paizhangCallback(string obj)
    {
        JObject keys = JToken.Parse(obj) as JObject;

        JObject keys1 = keys.GetValue("data") as JObject;

        Dictionary<string, JArray> Maps = keys1.ToObject<Dictionary<string, JArray>>();

        if (Maps.Count <= 0) return;
        array = Maps["开拓矿量"];
        array1 = Maps["采准矿量"];
        array2 = Maps["备采矿量"];

        if (indexx == 0)
        {
            InitData(array);
        }
        else if (indexx == 1) {

            InitData(array1);
        }
        else if (indexx == 2)
        {
            InitData(array2);
        }
    }

    
    void InitData(JArray array) {
        
        if (array!=null)
        {
            if (gameObjects == null) return;
            for (int i = 0; i < gameObjects.Count; i++)
            {
                Destroy(gameObjects[i].gameObject);
            }
            gameObjects.Clear();


            for (int i = 0; i < array.Count; i++)
            {
                JObject keys= array[i] as JObject;
                string middlePiece=keys.GetValue("middlePiece").ToString();
                string resourceReserves = keys.GetValue("resourceReserves").ToString();
                string avgTaste1 = keys.GetValue("avgTaste1").ToString();
                string metalNum1 = keys.GetValue("metalNum1").ToString();


                GameObject game= Instantiate(item,parent);
                game.SetActive(true);

                game.transform.GetChild(0).GetComponent<Text>().text=middlePiece;
                game.transform.GetChild(1).GetComponent<Text>().text = resourceReserves;
                game.transform.GetChild(2).GetComponent<Text>().text = avgTaste1;
                game.transform.GetChild(3).GetComponent<Text>().text = metalNum1;

                gameObjects.Add(game);
            }
        }
    }
    private void OnDestroy()
    {
        gameObjects = null;
    }
}
