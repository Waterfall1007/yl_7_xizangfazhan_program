using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Person_History_List_item : MonoBehaviour
{
    public Text xuhao;
    public Text pointzw;
    public Text time_;
    public void GetData(int index ,JObject data) {
        xuhao.text = index.ToString();

        pointzw .text=  data.GetValue("pointWz").ToString();
       // time_.text = data.GetValue("dataTime").ToString();
        time_.text = data.GetValue("arriveTime").ToString();
    }


}
