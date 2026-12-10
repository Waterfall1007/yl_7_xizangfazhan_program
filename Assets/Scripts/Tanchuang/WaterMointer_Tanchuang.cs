using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using XCharts;

public class WaterMointer_Tanchuang : BaseTanchuang
{
    public Text stationname;
    public Text jingqingzhuangtai;
    public Text systemTime;
    public string stationId;

    public Text anDan, O2, shuiWen, ph, wuShui,zongLin;

    public LineChart lineChart;

    public Button fangda_bt;
    public override void onInitData()
    {
        base.onInitData();
        //fangda_bt.onClick.AddListener(() => {
        //    ChartShowManager.Instance.ChartShow(lineChart.gameObject);
        //});
        stationname.text = dataset.GetValue("stationName").ToString();
        stationId = dataset.GetValue("stationId").ToString();
        systemTime.text = dataset.GetValue("createTime").ToString();
        // jingqingzhuangtai.text = dataset.GetValue("isAlarm").ToString() == "0" ? "<color=green>正常</color>" : "<color=red>报警</color>";

        JObject _realData = dataset["realTimeData"] as JObject;
        JArray _realList = _realData["dataList"] as JArray;
        if(_realList != null)
        {
            for(int i=0; i< _realList.Count; i++)
            {
                JObject _item = _realList[i] as JObject;

                string _fn = _item["factorName"].ToString();
                string _va = _item["monitorValue"].ToString();
                string _unit = _item["unitConcentration"].ToString();
                string _status = _item["warningStatus"].ToString();

                if (_fn== "氨氮")
                {
                    anDan.text = _va + _unit;

                    if (_status != "0")
                    {
                        anDan.color = Color.red;
                    }else
                    {
                        anDan.color = Color.white;

                    }

                }
                else if (_fn == "化学需氧量")
                {
                    O2.text = _va + _unit;

                    if (_status != "0")
                    {
                        O2.color = Color.red;
                    }
                    else
                    {
                        O2.color = Color.white;

                    }
                }
                else if (_fn == "水温")
                {
                    shuiWen.text = _va + _unit;

                    if (_status != "0")
                    {
                        shuiWen.color = Color.red;
                    }
                    else
                    {
                        shuiWen.color = Color.white;

                    }
                }
                else if (_fn == "pH值")
                {
                    ph.text = _va + _unit;

                    if (_status != "0")
                    {
                        ph.color = Color.red;
                    }
                    else
                    {
                        ph.color = Color.white;

                    }
                }
                else if (_fn == "矿洞涌水")
                {
                    wuShui.text = _va + _unit;

                    if (_status != "0")
                    {
                        wuShui.color = Color.red;
                    }
                    else
                    {
                        wuShui.color = Color.white;

                    }
                }
                else if (_fn == "总磷")
                {
                    zongLin.text = _va + _unit;

                    if (_status != "0")
                    {
                        zongLin.color = Color.red;
                    }
                    else
                    {
                        zongLin.color = Color.white;

                    }
                }


            }
        }


        JArray _history = dataset["historyList"] as JArray;

        DrawLineChaet(_history);


    }
     
    public void DrawLineChaet(JArray array)
    {

       // lineChart.ClearData();
        if (array == null || array.Count <= 0) return;
        Series series = lineChart.series;
        for(int i=0;i<series.list.Count; i++)
        {
            series.list[i].ClearData();
        }
        lineChart.GetXAxis(0).ClearData();

        for(int i=0;i<array.Count;i++)
        {
            JObject _dataItem = array[i]as JObject;
            string _timer = _dataItem["receiveDateTime"].ToString();

            lineChart.AddXAxisData(_timer);

            JArray _itemDatas = _dataItem["dataList"] as JArray;
            for(int j=0;j<_itemDatas.Count;j++)
            {
                JObject _it = _itemDatas[j] as JObject;

                string _fn = _it["factorName"].ToString();
                string _va = _it["monitorValue"].ToString();

                float _vvvF = 0;
                float.TryParse(_va, out _vvvF);


                if (_fn == "氨氮")
                {
                    lineChart.AddData(0, _vvvF);
                }
                else if (_fn == "化学需氧量")
                {
                    lineChart.AddData(1, _vvvF);

                }
                else if (_fn == "水温")
                {
                    lineChart.AddData(2, _vvvF);

                }
                else if (_fn == "pH值")
                {
                    lineChart.AddData(3, _vvvF);

                }
                else if (_fn == "矿洞涌水")
                {
                    lineChart.AddData(4, _vvvF);

                }
                else if (_fn == "总磷")
                {
                    lineChart.AddData(5, _vvvF);

                }

            }


        }




        //JObject itemsss = array[0] as JObject;
        //series.GetSerie(0).name = itemsss.GetValue("monitorType").ToString();
        //for (int i = 0; i < array.Count; i++)
        //{
        //    JObject item = array[i] as JObject;
        //    string monitorTime = item.GetValue("monitorTime").ToString();
        //    string monitorData = item.GetValue("monitorData").ToString();
        //    string alarmMax = item.GetValue("alarmMax").ToString();
        //    string alarmMin = item.GetValue("alarmMin").ToString();
        //    string[] str = monitorTime.Split(' ');
        //    if (string.IsNullOrEmpty(alarmMax))
        //    {
        //        lineChart.AddData(1, 0);
        //    }
        //    else
        //    {
        //        lineChart.AddData(1, float.Parse(alarmMax));
        //    }
        //    if (string.IsNullOrEmpty(alarmMin))
        //    {
        //        lineChart.AddData(2, 0);
        //    }
        //    else
        //    {
        //        lineChart.AddData(2, float.Parse(alarmMin));
        //    }
        //    lineChart.AddXAxisData(str[1]);

        //    float monitorDataF = 0;
        //    if (float.TryParse(monitorData, out monitorDataF))
        //    {
        //        lineChart.AddData(0, monitorDataF);

        //    }
        //    else
        //    {
        //        lineChart.AddData(0, 0);

        //    }


        //}
    }
 
}
