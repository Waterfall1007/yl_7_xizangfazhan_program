using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Person_jiankajilu_item : MonoBehaviour
{
    public Text shebeihao;
    public Text shibieka;
    public Text xingming;
    public Text bumen;
    public Text shijian;
    public Text kaoqin;
    public void GetData(Newtonsoft.Json.Linq.JObject keys) {
        string name = keys.GetValue("name").ToString();//人员名字
        string cardNo = keys.GetValue("cardNo").ToString();//报警类型
        string departName = keys.GetValue("departName").ToString();//部门名称
        string attendType = keys.GetValue("attendType").ToString();//考勤类型
        string recogTime = keys.GetValue("recogTime").ToString();//检卡时间
        string departId = keys.GetValue("deviceSn").ToString();//设备序列号

        shebeihao.text= departId;
        shibieka.text = cardNo;
        xingming.text = name;
        bumen.text = departName;
        shijian.text = recogTime;
        kaoqin.text = attendType;

    }
}
