using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Env_siteinfos_item_item : MonoBehaviour
{
    public Text name_;
    public Text danwei;
    public Image img;

    public Sprite[] sprites;
    public void GetData(Newtonsoft.Json.Linq.JObject ite) {

       string monitorType= ite.GetValue("monitorType").ToString() ;
       string monitorData= ite.GetValue("monitorData").ToString(); 
       string monitorUnit = ite.GetValue("monitorUnit").ToString();
       string isAlarm = ite.GetValue("isAlarm").ToString();
        name_.text = monitorType;
        danwei.text = monitorData + monitorUnit;
        if (monitorType== "∑ÁÀŸ"|| monitorType == "∑Á—π")
        {
            img.sprite = sprites[0];
        }
        else
        {
            img.sprite = sprites[1];
        }
        //if (isAlarm=="1")
        //{
        //    danwei.color = Color.red;
        //}
        //string monitorType = ite.GetValue("monitorType").ToString();

    }

}
