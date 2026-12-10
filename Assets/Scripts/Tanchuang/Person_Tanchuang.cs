using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
public class Person_Tanchuang : BaseTanchuang
{
    public Button guiji_bt;
    public Button shijiaogenshuii_bt;

    public Text person_name;//姓名
    public Text person_gonghao;//工号
    public Text person_shibiekahao;//识别卡号i
    public Text person_bumen;//部门
    public Text person_rujingweizhi;//入井位置
    public Text person_rujingshijian;//入井时间
    public Text person_rujingshichang;//入井时长
    public Text person_zuijinshijian;//入井时长
    public Text person_shangyiweizhi;//上一位置
    public Text person_dangqianweizhi;//当前位置
    public Text person_daodashijian;//上一位置
    public Text person_tingliushijian;//当前位置
    public string Devices;
    public override void Start()
    {
        base.Start();
        guiji_bt.onClick.AddListener(()=> {
            PersonHistoryManager.Instance.OpenHistory(dataset);

        });
        shijiaogenshuii_bt.onClick.AddListener(() =>{
            if (Devices!=null)
            {
                NameWay(DataManager.Instance.DevicesList[kDeviceIdentifier.SB_PersonSurveillance][Devices].GetComponent<Bubble>().Devices, 5, 3);
            }
            
        });
        ShowData();
    }
    void NameWay(GameObject Obj, int distance, float height)
    {
        Camera.main.gameObject.GetComponent<FollowTrackingCamera3>().HandleRefocus(Obj, distance, height);
        // GameManager.instance.mainCamera.gameObject.GetComponent<FollowTrackingCamera3>().HandleRefocus(Obj, distance, height);

    }
    void ShowData() {
        try
        {
            //personId
            Devices= dataset.GetValue("hatId").ToString();
            person_gonghao.text = dataset.GetValue("personCard").ToString();
            person_name.text = dataset.GetValue("name").ToString();
            person_shibiekahao.text = dataset.GetValue("personCard").ToString();
            person_bumen.text = dataset.GetValue("deptName").ToString();

           JObject iinfo = dataset.GetValue("info") as JObject;
            if (iinfo != null)
            {
                person_rujingweizhi.text = iinfo.GetValue("onPointWz").ToString(); //入井位置
                person_rujingshijian.text = iinfo.GetValue("ontime").ToString(); //入井位置;
                person_rujingshichang.text = iinfo.GetValue("leaveTime").ToString(); //入井时长
                person_zuijinshijian.text = iinfo.GetValue("alarmState").ToString(); //入井位置
                person_shangyiweizhi.text = iinfo.GetValue("upPointWz").ToString(); //入井位置
                person_dangqianweizhi.text = iinfo.GetValue("pointWz").ToString(); //入井位置
                person_daodashijian.text = iinfo.GetValue("inTime").ToString(); //入井位置
                person_tingliushijian.text = iinfo.GetValue("totalTime").ToString(); //停留时间;
            }
       }
       catch (System.Exception)
       {
       
       }
        

    }
   

}
