using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Dizhi_Receouces_item : MonoBehaviour
{
    public Text geologyType_text;
    public Text mineType_text;
    public Text resourceReserves_text;
    public Text avgTaste1_text;
    public Text metalNum1_text;

    internal void GetData(JObject items)
    {
        string geologyType= items.GetValue("geologyType").ToString();
        string mineType = items.GetValue("mineType").ToString();
        string resourceReserves = items.GetValue("resourceReserves").ToString();
        string avgTaste1 = items.GetValue("avgTaste1").ToString();
        string metalNum1 = items.GetValue("metalNum1").ToString();


        geologyType_text.text= geologyType;
        mineType_text.text = mineType; 
        resourceReserves_text.text = resourceReserves; 
        avgTaste1_text.text = avgTaste1; 
        metalNum1_text.text = metalNum1; 
    }
}
