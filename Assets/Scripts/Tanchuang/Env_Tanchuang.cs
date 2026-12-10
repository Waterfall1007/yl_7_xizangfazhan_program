using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using System;
using Newtonsoft.Json.Linq;
using XCharts;
public class Env_Tanchuang : BaseTanchuang
{
    public Text system_time;
    public Text stationname;
    public Text type;
    public Text jingqingzhuangtai;
    public string stationId;

    public GameObject item_prafab;
    public Transform paenet;

    public GameObject item_changebt;
    public Transform item_changebtpaenet;

    List<deviceId_map_Class> deviceId_Map_Classes = new List<deviceId_map_Class>();
    public LineChart lineChart;

    public Button fangda_bt;
    public override void Start()
    {
        base.Start();
        fangda_bt.onClick.AddListener(()=> {
            ChartShowManager.Instance.ChartShow(lineChart.gameObject);
        });
        stationname.text = dataset.GetValue("stationName").ToString();
        stationId= dataset.GetValue("stationId").ToString();
        type.text = "环境监测" ;
        jingqingzhuangtai.text = dataset.GetValue("isAlarm").ToString()=="0"? "<color=green>正常</color>" : "<color=red>报警</color>";
        RequestData();
    }
    private void Update()
    {
        system_time.text = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss");
    }

    void RequestData() {
#if EditorTest
        SiteStationCallback(FileTool.Read(GameManager.ENV_site));
#else
        string ip = Global.ServerIP + Global.HttpUrlMethod["Env_siteStation"];
        string msg = $"siteId={Global.siteID}&stationId={stationId}";
        NetworkManager.Instance.GeNetGetRequest(ip, msg, SiteStationCallback);

#endif


    }

    private void SiteStationCallback(string obj)
    {
        JObject data= JToken.Parse(obj) as JObject;
        JArray datata = data.GetValue("data") as JArray;
        JObject info_station= datata[0] as JObject;

        JArray realTimeOutList = JToken.Parse( info_station.GetValue("realTimeOutList").ToString()) as JArray;

        for (int i = 0; i < realTimeOutList.Count; i++)
        {
            JObject realTimeOutitem= realTimeOutList[i] as JObject;
            
            string deviceId = realTimeOutitem.GetValue("deviceId").ToString(); //根据id查找历史数据
            string monitorType = realTimeOutitem.GetValue("monitorType").ToString();//类型co还是风速
            string monitorUnit = realTimeOutitem.GetValue("monitorUnit").ToString();//单位
            string monitorData = realTimeOutitem.GetValue("monitorData").ToString();//单位
            JObject map = info_station.GetValue("map") as JObject;
            JArray array = map.GetValue(deviceId) as JArray;
            deviceId_map_Class deviceId_Map_Class = new deviceId_map_Class();
            deviceId_Map_Class.array1 = array;
            deviceId_Map_Class.monitorType = monitorType;
            deviceId_Map_Class.monitorUnit = monitorUnit;
            deviceId_Map_Class.monitorData = monitorData;
            deviceId_Map_Classes.Add(deviceId_Map_Class);
        }
        for (int i = 0; i < deviceId_Map_Classes.Count; i++)
        {
            GameObject game=  Instantiate(item_prafab,paenet);
            game.SetActive(true);
            game.GetComponent<Env_TanchuangType_Item>().GetData(deviceId_Map_Classes[i]);
            //生成切换button
            GameObject game_bt = Instantiate(item_changebt, item_changebtpaenet);
            game_bt.SetActive(true);
            game_bt.GetComponent<Env_TanchuangType_btItem>().GetData(deviceId_Map_Classes[i],this);
            env_TanchuangType_BtItems.Add(game_bt);
        }
        env_TanchuangType_BtItems[0].GetComponent<Env_TanchuangType_btItem>().RefushLineChartData();
    }
   public void DrawLineChaet(JArray array) {
       
        lineChart.ClearData();
        if (array==null || array.Count <= 0) return;
        Series series= lineChart.series;

        JObject itemsss = array[0] as JObject;
        series.GetSerie(0).name = itemsss.GetValue("monitorType").ToString();
        for (int i = 0; i < array.Count; i++)
        {
            JObject item= array[i] as JObject;
            string monitorTime=  item.GetValue("monitorTime").ToString();
            string monitorData = item.GetValue("monitorData").ToString();
            string alarmMax = item.GetValue("alarmMax").ToString();
            string alarmMin = item.GetValue("alarmMin").ToString();
            string[] str= monitorTime.Split(' ');
            if (string.IsNullOrEmpty(alarmMax))
            {
                lineChart.AddData(1,0);
            }
            else
            {
                lineChart.AddData(1, float.Parse(alarmMax));
            }
            if (string.IsNullOrEmpty(alarmMin))
            {
                lineChart.AddData(2, 0);
            }
            else
            {
                lineChart.AddData(2, float.Parse(alarmMin));
            }
            lineChart.AddXAxisData(str[1]);

            float monitorDataF = 0;
            if (float.TryParse(monitorData,out monitorDataF))
            {
                lineChart.AddData(0, monitorDataF);

            }else
            {
                lineChart.AddData(0, 0);

            }


        }
    }
    List<GameObject> env_TanchuangType_BtItems = new List<GameObject>();
    private void OnDestroy()
    {
        deviceId_Map_Classes.Clear();
        env_TanchuangType_BtItems.Clear();
        deviceId_Map_Classes = null;
        env_TanchuangType_BtItems = null;
    }
}
public class deviceId_map_Class {
  public  JArray array1;
  public  string monitorType;
  public  string monitorUnit;
    public string monitorData;
}