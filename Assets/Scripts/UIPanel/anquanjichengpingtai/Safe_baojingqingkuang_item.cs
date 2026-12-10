using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Safe_baojingqingkuang_item : MonoBehaviour
{
    public Text leix;
    public Text shijianl;
    public Text shijian;
    public Text zhuangtai;

    

    internal void GetData(JObject keys)
    {
        
        leix.text= keys.GetValue("name").ToString(); 
        shijianl.text = keys.GetValue("value1").ToString();
        shijian.text = keys.GetValue("value2").ToString();
        //0未处理1已处理
        zhuangtai.text = keys.GetValue("value3").ToString()=="1"?$"<color=green>{"已处理"}</color>": $"<color=red>{"未处理"}</color>";
    }
}
