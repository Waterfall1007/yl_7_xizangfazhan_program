using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Envkanban_panel_item_item : MonoBehaviour
{
    public Text name_;
    public Text vuale_;

    public void Getdata(JObject keys) {
        name_.text= keys.GetValue("name").ToString();
        vuale_.text = keys.GetValue("value1").ToString();

        //if (name_.text.Contains( "¿ªÍ£"))
        //{
        //    if (vuale_.text != "0.10")
        //    {
        //        vuale_.color = Color.red;
        //    }else
        //    {
        //        vuale_.color = Color.green;
        //    }
        //}


    }
}
