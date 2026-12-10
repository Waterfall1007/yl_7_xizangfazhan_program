using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
using LitJson;
using System;

public class PersonHistoryManager : UnitySinglon<PersonHistoryManager>
{
    public Person_History _History;
  
    public Canvas main_canvas;
    public JObject persondata;

    public bool IsHistory=false;
    public override void Awake()
    {
        base.Awake();
    }
    public float timeFlowRate=1f;
    Dictionary<string, GameObject> person_dic;
    void Start()
    {
        person_dic = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_PersonSurveillance];
    }
    public void OpenHistory(JObject persondata1) {
        persondata = persondata1;
       _History.gameObject.SetActive(true);
        main_canvas.gameObject.SetActive(false);
     
        foreach (var item in person_dic)
        {
            //查找是在线的_DataSet.GetValue("isOnline").ToString()
            Bubble bubble= item.Value.GetComponent<Bubble>();
            if (bubble.DataSet.GetValue("isOnline").ToString()=="1")
            {
                Person_Move person_Move = item.Value.GetComponent<Bubble>().Devices.GetComponent<Person_Move>();
                person_Move.zu001.SetActive(false);
            }
        }
       
    }
    public void CloseHistory() {
        _History.gameObject.SetActive(false);
        main_canvas.gameObject.SetActive(true);
        foreach (var item in person_dic)
        {
            Bubble bubble = item.Value.GetComponent<Bubble>();
            if (bubble.DataSet.GetValue("isOnline").ToString() == "1")
            {
                Person_Move person_Move = item.Value.GetComponent<Bubble>().Devices.GetComponent<Person_Move>();
                person_Move.zu001.SetActive(true);
            }
        }
        Destroy(deviceModel);
        Destroy(device);
        Camera.main.GetComponent<CameraFocus>().FocusTarget();
        IsHistory = false;
        DrawLine.Instance.ClearLine();
    }
    public void StartHistory()
    {
        if (IsHistory) return;
        IsHistory = true;
        string starttime=  _History.datePickerl.Ref_InputField.text + " "+_History.choiceTime1.ShowText.text;
        string endtime = _History.datePickerl.Ref_InputField.text + " "+_History.choiceTime2.ShowText.text;

        string personId= persondata.GetValue("personId").ToString();
        //先不生成人员模型//先请求数据，返回数据了才开始历史轨迹
 

        
#if EditorTest
        string datar = FileTool.Read(GameManager.TestPersonJson1);
        Historyback(datar);
#else
        //  NetworkManager.Instance.GeNetPostRequest(msg.ToJson(),
        //    Global.ServerIP + Global.HttpUrlMethod["PeopleHistoricalTrack"]
        //     , Historyback);

        string msg = $"endTime={endtime}&personId={personId}&startTime={starttime}&isHistory=0";
        NetworkManager.Instance.GeNetGetRequest(Global.ServerIP + Global.HttpUrlMethod["PeopleHistoricalTrack"], msg, Historyback);

#endif

    }

    private void Historyback(string obj)
    {
        //轨迹回调
        Debug.LogError("Historyback:" + obj);
        JObject json = null;
        JArray json0 = null;
        json = JObject.Parse(obj) as JObject;
        json0 = json.GetValue("data") as JArray;
        if (json0.Count>0)
        {

            List<DateVector3> dateVector3s = ConvertGPS.PointXYZ_method(json0);
            //画线
            DrawLine.Instance.DrawAPolyline(dateVector3s);
            //轨迹列表
            _History._Historylist.GetList(json0);
            //创建人物
            CreatePersonClone(persondata, dateVector3s);
        }
        else
        {
            //提示无轨迹
        }
    }
    GameObject deviceModel = null;
    GameObject device = null;
    void CreatePersonClone(JObject persondata, List<DateVector3> dateVector3s)
    {//需要知道是谁需要开启轨迹功能
        
        //需要生成在人员历史轨迹下的canvas
        deviceModel = Instantiate(UIControler.Instance.PersonBubble(), _History.DisplaysUI);
        device = Instantiate(ModelManager.Instance.Personobj, ModelManager.Instance.DisplaysDevices);

        deviceModel.transform.GetChild(0).GetComponent<Text>().text = persondata.GetValue("name").ToString();
        deviceModel.GetComponent<BubblePerson>().DevicesID = persondata.GetValue("hatId").ToString();
        //这里不同的设备类型不同的kid
        deviceModel.GetComponent<BubblePerson>().KID = kDeviceIdentifier.SB_PersonHistory;
        deviceModel.GetComponent<BubblePerson>().Devices = device;


        deviceModel.GetComponent<BubblePerson>().Devices.transform.GetChild(1).gameObject.AddComponent<Pro_old>();
        deviceModel.GetComponent<BubblePerson>().Devices.transform.GetChild(1).gameObject.GetComponent<Pro_old>().blood = deviceModel.GetComponent<Image>();

        deviceModel.name = $"{persondata.GetValue("name").ToString()}";
        deviceModel.GetComponent<BubblePerson>().Devices.name = $"{persondata.GetValue("name").ToString()}"+"History_person";

        PersonHistoryMove person_Move = device.AddComponent<PersonHistoryMove>();
        person_Move.poersonID = persondata.GetValue("personId").ToString();
        PersonHistoryManager.Instance._History.spped_slider.onValueChanged.AddListener(person_Move.ChangetimeMaxFlow);
        person_Move.TrackPlayback(dateVector3s);
        deviceModel.GetComponent<BubblePerson>().DataSet = persondata;

        //人员的位置从轨迹的数据上请求拿到第一个点的位置
        device.transform.position = dateVector3s[0].vector3;

        FollowTrackingCamera3._Instance.ChangeToTrackState(device.transform
           , Vector3.zero
           , 5
           , CameraState.Tarck, 2);
    }
}
