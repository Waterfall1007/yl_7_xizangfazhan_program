using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Serialization;
using UnityEngine.UI;
public class ShowTime : MonoBehaviour
{
    public Text 年月日;
    public Text 时分秒;
    int year;
    int month;
    int day;
    int hour;
    int minute;
    int secind;

    void Update()
    {
        year = System.DateTime.Now.Year;  //当前时间（年）
        month = System.DateTime.Now.Month; //当前时间（月）
        day = System.DateTime.Now.Day;    // 当前时间(日)
        hour = System.DateTime.Now.Hour;  // 当前时间(时)
        minute = System.DateTime.Now.Minute;  // 当前时间(分)
        secind = System.DateTime.Now.Second; // 当前时间(秒)
        //showText.text = year + "年" + month + "月" + day + "日" + "   " + hour + ":" + minute + ":" + secind;
        年月日.text = year + "年" + month + "月" + day + "日";
        时分秒.text = string.Format("{0:D2}:{1:D2}:{2:D2}", hour, minute, secind);
    }
}
