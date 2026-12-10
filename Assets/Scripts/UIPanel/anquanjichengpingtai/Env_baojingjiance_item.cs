using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Env_baojingjiance_item : MonoBehaviour
{
    public Text zhongduan;
    public Text jizhan;
    public Text shebei;
    public Text baojing_shijian;
    public Text baojing_shichang;

    public void GetData(JObject data) {

        string middlePiece = data.GetValue("middlePiece").ToString();
        string stationName = data.GetValue("stationName").ToString();
        string deviceName = data.GetValue("deviceName").ToString();
        string alarmBegin = data.GetValue("alarmBegin").ToString();
        string alarmDuration = data.GetValue("alarmDuration").ToString();

        zhongduan.text= middlePiece;
        jizhan.text = stationName;
        shebei.text = deviceName;
        baojing_shijian.text = alarmBegin;
        baojing_shichang.text = alarmDuration;



    }
}
