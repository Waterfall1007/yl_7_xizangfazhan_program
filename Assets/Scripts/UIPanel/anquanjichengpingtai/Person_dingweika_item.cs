using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
public class Person_dingweika_item : MonoBehaviour
{
    public Text name_txt;

    public Slider on_slider;
    public Slider out_slicer;

    public Text on_txt;
    public Text out_txt;
    public void GetData(JObject item) {

        string name_=   item.GetValue("name").ToString();
        string online = item.GetValue("value1").ToString();
       // string outline = item.GetValue("value2").ToString();
        string zongshu = item.GetValue("value3").ToString();

        name_txt.text = name_;
        on_txt.text = online;
       // out_txt.text = outline;
        int on, outl, zong = 0;

        if (int.TryParse(online,out on))
        {

        }
        //if (int.TryParse(outline, out outl))
        //{

        //}
        if (int.TryParse(zongshu, out zong))
        {

        }
        if (zong!=0)
        {
            float on_slic = on / zong;
           // float out_slic = outl / zong;
            on_slider.value = on_slic;
           // out_slicer.value = out_slic;
        }
        else
        {
            Debug.LogError("×ÜÊýÎª0:"+name_);
        }
        
    }
}
