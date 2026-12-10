using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Env_TanchuangType_btItem : MonoBehaviour
{
    private Button bt;
    JArray jArray = null;
    public Text name_;
    private Env_Tanchuang _Tanchuang;
    void Start()
    {
        bt = GetComponent<Button>();
        bt.onClick.AddListener(RefushLineChartData);
    }

    public void RefushLineChartData()
    {
        Debug.LogError("ª≠œﬂ¡À");
        _Tanchuang.DrawLineChaet(jArray);
    }

    internal void GetData(deviceId_map_Class array1,Env_Tanchuang env_)
    {
        name_ .text= array1.monitorType;
        jArray = array1.array1;
        _Tanchuang = env_;
    }
}
