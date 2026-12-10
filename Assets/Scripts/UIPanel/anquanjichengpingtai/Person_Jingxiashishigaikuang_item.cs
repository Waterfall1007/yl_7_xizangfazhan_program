using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Person_Jingxiashishigaikuang_item : MonoBehaviour
{
    public Text xuhao;
    public Text fenduan;
    public Text carno;
    public Text xingming;
    public Text xiajingshichang;

    internal void GetData(int index,Newtonsoft.Json.Linq.JObject value)
    {
        xuhao.text= index.ToString();
        fenduan.text = value.GetValue("pointAddress").ToString() ;//pointAddress
        carno.text = value.GetValue("personCard").ToString();//pointAddress
        xingming.text = value.GetValue("name").ToString();//pointAddress
        Newtonsoft.Json.Linq.JObject keys= value.GetValue("info") as Newtonsoft.Json.Linq.JObject;//inAreaTime
        if (keys!=null)
        {
            xiajingshichang.text = keys.GetValue("leaveTime").ToString();
        }
    }
}
