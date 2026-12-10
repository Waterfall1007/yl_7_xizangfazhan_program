using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Person_baojingjiance_item : MonoBehaviour
{
    public Text leixing;
    public Text xingming;
    public Text baojingshijian;
    public Text chulizhuangtai;
    public Text baojingneirong;

    public void GetData(Newtonsoft.Json.Linq.JObject keys) {
        string personName = keys.GetValue("personName").ToString();//人员名字
        string warnType = keys.GetValue("warnType").ToString();//报警类型
        string remark = keys.GetValue("remark").ToString();//报警内容
        string warnDateTime = keys.GetValue("warnDateTime").ToString();//报警时间
        string isFinish = keys.GetValue("isFinish").ToString();//1处理0未处理

        leixing.text= warnType;
        xingming.text = personName;
        baojingshijian.text= warnDateTime;
        baojingneirong.text = remark;
        float finsh = 0;
        if (float.TryParse(isFinish,out finsh))
        {
            if (finsh==0)
            {
                chulizhuangtai.text = "<color=red>未处理</color>";
            }
            else if (finsh==1)
            {
                chulizhuangtai.text = "<color=green>已处理</color>"; 
            }
        }
       

    }

    
}
