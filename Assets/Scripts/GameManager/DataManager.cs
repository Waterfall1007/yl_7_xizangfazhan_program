using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;

public class DataManager : MonoBehaviour
{
    public static DataManager Instance;
    public float VideoRefushTime = 10f;
    public float PersonRefushTime = 5f;
    //所有设备
    // kDeviceIdentifier=类型;string=设备ID;GameObject=设备气泡;
    public Dictionary<kDeviceIdentifier, Dictionary<string, GameObject>> DevicesList = new Dictionary<kDeviceIdentifier, Dictionary<string, GameObject>>();
    //所有设备 类型，设备id 数据
    public Dictionary<kDeviceIdentifier, Dictionary<string, JObject>> DevicesList_data = new Dictionary<kDeviceIdentifier, Dictionary<string, JObject>>();

    //所有的设备模型位置
    public Dictionary<kDeviceIdentifier, Dictionary<string, Vector3>> DevicesList_modelPos = new Dictionary<kDeviceIdentifier, Dictionary<string, Vector3>>();

    public JObject VideoList_AC;
    public void Awake()
    {
        Instance = this;
        InitData();
       

    }
    private void Start()
    {
        ReadPeopleGPSfile();
        ReadVideoModelPosition();
        // ReadJizhanPosition();
        ReadEnvModelPosition();
        ReadWaterMointerModelPosition();
        // GetDATA();

    }

    private void ReadPeopleGPSfile()
    {
        string data = FileTool.Read(GameManager.People_GPSRefushTime);
        JObject datda = JToken.Parse(data) as JObject;
        JObject keys = datda.GetValue("data") as JObject;
        int Fisttimeone = int.Parse(keys.GetValue("Fisttimeone").ToString());
        int Fisttimetwo = int.Parse(keys.GetValue("Fisttimetwo").ToString());
        float Sencondtimeone = float.Parse(keys.GetValue("Sencondtimeone").ToString());
        float Sencondtimetwo = float.Parse(keys.GetValue("Sencondtimetwo").ToString());
        GameManager.Fisttimeone = Fisttimeone;
        GameManager.Fisttimetwo = Fisttimetwo;
        GameManager.Sencondtimeone = Sencondtimeone;
        GameManager.Sencondtimetwo = Sencondtimetwo;
    }

    public void GetDATA()
    {
        print("请求数据");
        GetData_env();
        GetData_video();
        GetData_person();

    }

    public  void StopGetData()
    {
        if (EnvCoroutine != null)
        {
            StopCoroutine(EnvCoroutine);
        }
        if(VideoCoroutine!=null)
        {
            StopCoroutine(VideoCoroutine);
        }
        if (PersonCoroutine!=null)
        {
            StopCoroutine(PersonCoroutine);
        }
        if (waterMointerCoroutine != null)
        {
            StopCoroutine(waterMointerCoroutine);
        }

    }

    Coroutine VideoCoroutine = null;
    Coroutine EnvCoroutine = null;
    Coroutine PersonCoroutine = null;
    Coroutine waterMointerCoroutine = null;

    public void GetData_env()
    {
        EnvCoroutine = StartCoroutine(RequestData_Env());

        //if (EnvCoroutine == null)
        //{
        //}
    }

    /// <summary>
    /// 2025-08-20 xiao add 
    /// 水质监测
    /// </summary>
    public void GetData_waterMointer()
    {
        waterMointerCoroutine = StartCoroutine(RequestData_WaterMointer());

    }
    private IEnumerator RequestData_WaterMointer()
    {
        // while (true)
        {
#if EditorTest
            //string ip = "http://10.130.10.4:8300/vrmine/vrmine/tmEnvStation/selectList"; 

            WaterMointerListCallBack(FileTool.Read(GameManager.WaterMointer_List));
            JiFangDongShiListCallBack(FileTool.Read(GameManager.JiFangDongShi_List));

#else
            string ip = Global.ServerIP + Global.HttpUrlMethod["WaterMointerList"];
            LitJson.JsonData jsonData = new LitJson.JsonData();
            jsonData["siteId"] = Global.siteID;
            NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(jsonData), ip, WaterMointerListCallBack);

            string jifangIP = Global.ServerIP + Global.HttpUrlMethod["JiFangDongShiList"];
            LitJson.JsonData jifangJsonData = new LitJson.JsonData();
            jifangJsonData["siteId"] = Global.siteID;
            NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(jifangJsonData), jifangIP, JiFangDongShiListCallBack);
#endif
            yield return new WaitForSeconds(VideoRefushTime);

            waterMointerCoroutine = StartCoroutine(RequestData_WaterMointer());
        }
    }
    private void JiFangDongShiListCallBack(string obj)
    {

        if (obj == null) return;

        JObject thrity_datas = JToken.Parse(obj) as JObject;
        JArray datada = thrity_datas.GetValue("data") as JArray;
        Dictionary<string, JObject> dictionary = new Dictionary<string, JObject>();
        if (datada == null) return;

        foreach (JObject deviceModelNetData in datada)
        {
            dictionary.Add(deviceModelNetData.GetValue("ftypeName").ToString(), deviceModelNetData);
        }
        foreach (KeyValuePair<string, JObject> DeviceModelNetData in dictionary)
        {
            if (DevicesList[kDeviceIdentifier.SB_JiFangDongShi].ContainsKey(DeviceModelNetData.Key))
            {
                Bubble bubble = DevicesList[kDeviceIdentifier.SB_JiFangDongShi][DeviceModelNetData.Key].GetComponent<Bubble>();
                bubble.DataSet = DeviceModelNetData.Value;
                DevicesList_data[kDeviceIdentifier.SB_JiFangDongShi][DeviceModelNetData.Value.GetValue("ftypeName").ToString()] = DeviceModelNetData.Value;
            }
            else
            {
                GameObject deviceData = TryGenerateModel_JiFangDongShi(DeviceModelNetData.Value, kDeviceIdentifier.SB_JiFangDongShi);
                if (deviceData != null)
                {
                    DevicesList[kDeviceIdentifier.SB_JiFangDongShi].Add(DeviceModelNetData.Value.GetValue("ftypeName").ToString(), deviceData);

                    DevicesList_data[kDeviceIdentifier.SB_JiFangDongShi].Add(DeviceModelNetData.Value.GetValue("ftypeName").ToString(), DeviceModelNetData.Value);
                }
            }

        }
        dictionary.Clear();
        dictionary = null;


    }
    private void WaterMointerListCallBack(string obj)
    {
        if (obj == null) return;
        JObject thrity_datas = JToken.Parse(obj) as JObject;
        JArray datada = thrity_datas.GetValue("data") as JArray;
        Dictionary<string, JObject> dictionary = new Dictionary<string, JObject>();
        if (datada == null) return;
        foreach (JObject deviceModelNetData in datada)
        {
            dictionary.Add(deviceModelNetData.GetValue("stationId").ToString(), deviceModelNetData);
        }
        foreach (KeyValuePair<string, JObject> DeviceModelNetData in dictionary)
        {
            if (DevicesList[kDeviceIdentifier.SB_WaterMointer].ContainsKey(DeviceModelNetData.Key))
            {
                Bubble bubble = DevicesList[kDeviceIdentifier.SB_WaterMointer][DeviceModelNetData.Key].GetComponent<Bubble>();
                bubble.DataSet = DeviceModelNetData.Value;
                DevicesList_data[kDeviceIdentifier.SB_WaterMointer][DeviceModelNetData.Value.GetValue("stationId").ToString()] = DeviceModelNetData.Value;
            }
            else
            {
                GameObject deviceData = TryGenerateModel_WaterMointer(DeviceModelNetData.Value, kDeviceIdentifier.SB_WaterMointer);
                if (deviceData != null)
                {
                    DevicesList[kDeviceIdentifier.SB_WaterMointer].Add(DeviceModelNetData.Value.GetValue("stationId").ToString(), deviceData);

                    DevicesList_data[kDeviceIdentifier.SB_WaterMointer].Add(DeviceModelNetData.Value.GetValue("stationId").ToString(), DeviceModelNetData.Value);
                }
            }

        }
        dictionary.Clear();
        dictionary = null;


    }
    private GameObject TryGenerateModel_JiFangDongShi(JObject DeviceNetModel, kDeviceIdentifier sB_WaterSurveillance)
    {
        if (DeviceNetModel == null)
        {
            return null;
        }
        GameObject deviceModel = null;
        GameObject device = null;

        //if (ShowHideManager.Instance.showSettingModel.WaterMointer_model)
        //{
        //    deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.DisplaysDevices());
        //    device = Instantiate(ModelManager.Instance.Envobj, ModelManager.Instance.DisplaysDevices); //换摄像机的ModelManager.Instance.Envobj
        //}
        //else
        {
            deviceModel = Instantiate(UIControler.Instance.WaterDeviceBubble(), UIControler.Instance.DisplaysDevices());
            device = Instantiate(ModelManager.Instance.Envobj, ModelManager.Instance.DisplaysDevices);
        }
        //不同的类型物体生成用不同的字段
        deviceModel.transform.GetChild(0).GetComponent<Text>().text = DeviceNetModel.GetValue("ftypeName").ToString();
        deviceModel.GetComponent<Bubble>().DevicesID = DeviceNetModel.GetValue("ftypeName").ToString();
        //这里不同的设备类型不同的kid
        deviceModel.GetComponent<Bubble>().KID = sB_WaterSurveillance;
        deviceModel.GetComponent<Bubble>().Devices = device;
        deviceModel.GetComponent<Bubble>().DataSet = DeviceNetModel;

        Pro_old _Old = deviceModel.GetComponent<Bubble>().Devices.transform.GetChild(1).gameObject.AddComponent<Pro_old>();
        _Old.blood = deviceModel.GetComponent<Image>();

        deviceModel.name = $"{DeviceNetModel.GetValue("ftypeName").ToString()}";
        deviceModel.GetComponent<Bubble>().Devices.name = $"{DeviceNetModel.GetValue("ftypeName").ToString()}";


        //根据名称匹配位置(环境根据id去匹配模型)
        string modelName = DeviceNetModel.GetValue("ftypeName").ToString();
        if (!string.IsNullOrEmpty(modelName))
        {
            string cname = modelName;
            if (DevicesList_modelPos[sB_WaterSurveillance].ContainsKey(cname))
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = DevicesList_modelPos[sB_WaterSurveillance][cname];
            }
            else
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = new Vector3(0, 1000, 0);
            }
        }
        else
        {
            deviceModel.GetComponent<Bubble>().Devices.transform.position = new Vector3(0, 1000, 0);

        }
        return deviceModel;
    }

    private GameObject TryGenerateModel_WaterMointer(JObject DeviceNetModel, kDeviceIdentifier sB_WaterSurveillance)
    {
        if (DeviceNetModel == null)
        {
            return null;
        }
        GameObject deviceModel = null;
        GameObject device = null;

        //if (ShowHideManager.Instance.showSettingModel.WaterMointer_model)
        //{
        //    deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.DisplaysDevices());
        //    device = Instantiate(ModelManager.Instance.Envobj, ModelManager.Instance.DisplaysDevices); //换摄像机的ModelManager.Instance.Envobj
        //}
        //else
        {
            deviceModel = Instantiate(UIControler.Instance.WaterDeviceBubble(), UIControler.Instance.DisplaysDevices());
            device = Instantiate(ModelManager.Instance.Envobj, ModelManager.Instance.DisplaysDevices);
        }
        //不同的类型物体生成用不同的字段
        deviceModel.transform.GetChild(0).GetComponent<Text>().text = DeviceNetModel.GetValue("stationName").ToString();
        deviceModel.GetComponent<Bubble>().DevicesID = DeviceNetModel.GetValue("stationId").ToString();
        //这里不同的设备类型不同的kid
        deviceModel.GetComponent<Bubble>().KID = sB_WaterSurveillance;
        deviceModel.GetComponent<Bubble>().Devices = device;
        deviceModel.GetComponent<Bubble>().DataSet = DeviceNetModel;

        Pro_old _Old = deviceModel.GetComponent<Bubble>().Devices.transform.GetChild(1).gameObject.AddComponent<Pro_old>();
        _Old.blood = deviceModel.GetComponent<Image>();

        deviceModel.name = $"{DeviceNetModel.GetValue("stationName").ToString()}";
        deviceModel.GetComponent<Bubble>().Devices.name = $"{DeviceNetModel.GetValue("stationName").ToString()}";


        //根据名称匹配位置(环境根据id去匹配模型)
        string modelName = DeviceNetModel.GetValue("stationName").ToString();
        if (!string.IsNullOrEmpty(modelName))
        {
            string cname =  modelName;
            if (DevicesList_modelPos[sB_WaterSurveillance].ContainsKey(cname))
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = DevicesList_modelPos[sB_WaterSurveillance][cname];
            }
            else
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = new Vector3(0, 1000, 0);
            }
        }
        else
        {
            deviceModel.GetComponent<Bubble>().Devices.transform.position = new Vector3(0, 1000, 0);

        }
        return deviceModel;
    }

    public void GetData_person()
    {
        PersonCoroutine = StartCoroutine(RefushData_Personlist());

        //if (PersonCoroutine == null)
        //{
        //}

    }
    public void GetData_video()
    {
        VideoCoroutine = StartCoroutine(RequestData_video());

        //if (VideoCoroutine == null)
        //{
        //}
    }
    private IEnumerator RequestData_Env()
    {
       // while (true)
        {
#if EditorTest
            //string ip = "http://10.130.10.4:8300/vrmine/vrmine/tmEnvStation/selectList"; 

            EnvListCallBack(FileTool.Read(GameManager.ENV_List));

#else
            string ip = Global.ServerIP + Global.HttpUrlMethod["EnvironmentList"];
            LitJson.JsonData jsonData = new LitJson.JsonData();
            jsonData["region"] = 2;
            jsonData["siteId"] = Global.siteID;
            NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(jsonData), ip, EnvListCallBack);
#endif
            yield return new WaitForSeconds(VideoRefushTime);

            EnvCoroutine =  StartCoroutine(RequestData_Env());
        }
    }

    private void EnvListCallBack(string obj)
    {
        if (obj == null) return;
        JObject thrity_datas = JToken.Parse(obj) as JObject;
        JArray datada = thrity_datas.GetValue("data") as JArray;
        Dictionary<string, JObject> dictionary = new Dictionary<string, JObject>();
        if (datada == null) return;
        foreach (JObject deviceModelNetData in datada)
        {
            dictionary.Add(deviceModelNetData.GetValue("stationId").ToString(), deviceModelNetData);
        }
        foreach (KeyValuePair<string, JObject> DeviceModelNetData in dictionary)
        {
            if (DevicesList[kDeviceIdentifier.SB_EnvironmentSurveillance].ContainsKey(DeviceModelNetData.Key))
            {
                Bubble bubble = DevicesList[kDeviceIdentifier.SB_EnvironmentSurveillance][DeviceModelNetData.Key].GetComponent<Bubble>();
                bubble.DataSet = DeviceModelNetData.Value;
                DevicesList_data[kDeviceIdentifier.SB_EnvironmentSurveillance][DeviceModelNetData.Value.GetValue("stationId").ToString()] = DeviceModelNetData.Value;
            }
            else
            {
                GameObject deviceData = TryGenerateModel_Environment(DeviceModelNetData.Value, kDeviceIdentifier.SB_EnvironmentSurveillance);
                if (deviceData != null)
                {
                    DevicesList[kDeviceIdentifier.SB_EnvironmentSurveillance].Add(DeviceModelNetData.Value.GetValue("stationId").ToString(), deviceData);

                    DevicesList_data[kDeviceIdentifier.SB_EnvironmentSurveillance].Add(DeviceModelNetData.Value.GetValue("stationId").ToString(), DeviceModelNetData.Value);
                }
            }

        }
        dictionary.Clear();
        dictionary = null;


    }


    IEnumerator RefushData_Personlist()
    {

#if EditorTest
            //假设获取到数据
            string sddad = FileTool.Read(GameManager.TestPersonListJson);
            PersonCallBack(sddad);
            //string ip = "http://8.131.240.158:8300/vrmine/vrmine/tmSafeHat/selectIndexInfo";
#else
            string ip = Global.ServerIP + Global.HttpUrlMethod["ListOfPeople"];
            NetworkManager.Instance.GeNetPostRequest("{}", ip, PersonCallBack);

#endif
            yield return new WaitForSeconds(PersonRefushTime);

            PersonCoroutine = StartCoroutine(RefushData_Personlist());

    }

    private void PersonCallBack(string data)
    {
        JObject keys = JToken.Parse(data) as JObject;
        JObject keys1 = keys.GetValue("data") as JObject;
        JArray array = keys1.GetValue("tmSafePersonOuts") as JArray;
        Dictionary<string, JObject> dictionary = new Dictionary<string, JObject>();
        if (array == null) return;
        foreach (JObject deviceModelNetData in array)
        {
            dictionary.Add(deviceModelNetData.GetValue("hatId").ToString(), deviceModelNetData);
        }
        foreach (KeyValuePair<string, JObject> DeviceModelNetData in dictionary)
        {
            if (DevicesList[kDeviceIdentifier.SB_PersonSurveillance].ContainsKey(DeviceModelNetData.Key))
            {
                Bubble bubble = DevicesList[kDeviceIdentifier.SB_PersonSurveillance][DeviceModelNetData.Key].GetComponent<Bubble>();
                bubble.DataSet = DeviceModelNetData.Value;
                DevicesList_data[kDeviceIdentifier.SB_PersonSurveillance][DeviceModelNetData.Value.GetValue("hatId").ToString()] = DeviceModelNetData.Value;
            }
            else
            {
                GameObject deviceData = TryGenerateModel_Person(DeviceModelNetData.Value, kDeviceIdentifier.SB_PersonSurveillance);
                if (deviceData != null)
                {
                    DevicesList[kDeviceIdentifier.SB_PersonSurveillance].Add(DeviceModelNetData.Value.GetValue("hatId").ToString(), deviceData);

                    DevicesList_data[kDeviceIdentifier.SB_PersonSurveillance].Add(DeviceModelNetData.Value.GetValue("hatId").ToString(), DeviceModelNetData.Value);
                }
            }
        }
        dictionary.Clear();
        dictionary = null;
    }



    IEnumerator RequestData_video()
    {

       // while (true)
        {
#if EditorTest
            //VideoCallBack(FileTool.Read(GameManager.Video_ListInfos));
            VideoCallBack(FileTool.Read(GameManager.Video_Shipinqiang));

#else

            string ip = Global.ServerIP + Global.HttpUrlMethod["MonitoringLists"];
            VideoData data = new VideoData();
            data.siteId = Global.siteID;
            NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(data), ip, VideoCallBack);

           
#endif
            yield return new WaitForSeconds(VideoRefushTime);

            VideoCoroutine = StartCoroutine(RequestData_video());

        }
    }
    /// <summary>
    /// 视频列表接口返回
    /// </summary>
    /// <param name="obj"></param>
    private void VideoListCallback(string obj)
    {

        //VideoList_AC = videos_array;

    }

    void VideoCallBack(string obj)
    {
        //Debug.LogError("视频列表："+obj);
        JObject data_ = JToken.Parse(obj) as JObject;
        JArray videos_array = data_.GetValue("data") as JArray;
        if (videos_array == null) return;
        Dictionary<string, JObject> dictionary = new Dictionary<string, JObject>();

        foreach (JObject deviceModelNetData in videos_array)
        {
            dictionary.Add(deviceModelNetData.GetValue("id").ToString(), deviceModelNetData);
        }

        foreach (KeyValuePair<string, JObject> DeviceModelNetData in dictionary)
        {

            if (DevicesList[kDeviceIdentifier.SB_VideoSurveillance].ContainsKey(DeviceModelNetData.Key))
            {
                Bubble bubble = DevicesList[kDeviceIdentifier.SB_VideoSurveillance][DeviceModelNetData.Key].GetComponent<Bubble>();
                //bubble.ItemWay(gpsDeviceModelNetData.Value);
                bubble.DataSet = DeviceModelNetData.Value;
                //刷新数据
                DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance][DeviceModelNetData.Value.GetValue("id").ToString()] = DeviceModelNetData.Value;
            }
            else
            {
                //生成数据
                GameObject deviceData = TryGenerateModel_Video(DeviceModelNetData.Value, kDeviceIdentifier.SB_VideoSurveillance);
                if (deviceData != null)
                {
                    DevicesList[kDeviceIdentifier.SB_VideoSurveillance].Add(DeviceModelNetData.Value.GetValue("id").ToString(), deviceData);

                    DevicesList_data[kDeviceIdentifier.SB_VideoSurveillance].Add(DeviceModelNetData.Value.GetValue("id").ToString(), DeviceModelNetData.Value);
                }
            }
        }
        dictionary.Clear();
        dictionary = null;
    }


    private GameObject TryGenerateModel_Environment(JObject DeviceNetModel, kDeviceIdentifier sB_EnvironmentSurveillance)
    {
        if (DeviceNetModel == null)
        {
            return null;
        }
        GameObject deviceModel = null;
        GameObject device = null;

        if (ShowHideManager.Instance.showSettingModel.huanjing_model)
        {
            deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.DisplaysDevices());
            device = Instantiate(ModelManager.Instance.Envobj, ModelManager.Instance.DisplaysDevices); //换摄像机的ModelManager.Instance.Envobj
        }
        else
        {
            deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.HiddenDevices());
            device = Instantiate(ModelManager.Instance.Envobj, ModelManager.Instance.HideDevices);
        }
        //不同的类型物体生成用不同的字段
        deviceModel.transform.GetChild(0).GetComponent<Text>().text = DeviceNetModel.GetValue("middlePiece").ToString()+"-"+ DeviceNetModel.GetValue("stationName").ToString();
        deviceModel.GetComponent<Bubble>().DevicesID = DeviceNetModel.GetValue("stationId").ToString();
        //这里不同的设备类型不同的kid
        deviceModel.GetComponent<Bubble>().KID = sB_EnvironmentSurveillance;
        deviceModel.GetComponent<Bubble>().Devices = device;
        deviceModel.GetComponent<Bubble>().DataSet = DeviceNetModel;

        Pro_old _Old = deviceModel.GetComponent<Bubble>().Devices.transform.GetChild(1).gameObject.AddComponent<Pro_old>();
        _Old.blood = deviceModel.GetComponent<Image>();

        deviceModel.name = $"{DeviceNetModel.GetValue("stationName").ToString()}";
        deviceModel.GetComponent<Bubble>().Devices.name = $"{DeviceNetModel.GetValue("stationName").ToString()}";


        //根据名称匹配位置(环境根据id去匹配模型)
        string modelName = DeviceNetModel.GetValue("stationName").ToString();
        string middlePieceName = DeviceNetModel.GetValue("middlePiece").ToString();
        if (!string.IsNullOrEmpty(modelName)&&!string.IsNullOrEmpty(middlePieceName))
        {
            string cname = middlePieceName + "-" + modelName;
            if (DevicesList_modelPos[sB_EnvironmentSurveillance].ContainsKey(cname))
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = DevicesList_modelPos[sB_EnvironmentSurveillance][cname];
            }
            else
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = new Vector3(0, 1000, 0);
            }
        }
        else
        {
            deviceModel.GetComponent<Bubble>().Devices.transform.position = new Vector3(0, 1000, 0);
            //deviceModel.GetComponent<Bubble>().Devices.transform.position = ConvertGPS.PointGps(DeviceNetModel.GetValue("lon").ToString(), DeviceNetModel.GetValue("lat").ToString());
        }
        return deviceModel;
    }
    private GameObject TryGenerateModel_Video(JObject DeviceNetModel, kDeviceIdentifier sB_EnvironmentSurveillance)
    {
        //DeviceModelInformation result;

        if (DeviceNetModel == null)
        {
            return null;
        }
        GameObject deviceModel = null;
        GameObject device = null;

        if (ShowHideManager.Instance.showSettingModel.shipin_model)
        {
            deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.DisplaysDevices());
            device = Instantiate(ModelManager.Instance.Videoobj, ModelManager.Instance.DisplaysDevices); //换摄像机的ModelManager.Instance.Envobj
        }
        else
        {
            deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.HiddenDevices());
            device = Instantiate(ModelManager.Instance.Videoobj, ModelManager.Instance.HideDevices);
        }

        //不同的类型物体生成用不同的字段
        deviceModel.transform.GetChild(0).GetComponent<Text>().text = DeviceNetModel.GetValue("videoName").ToString();
        deviceModel.GetComponent<Bubble>().DevicesID = DeviceNetModel.GetValue("id").ToString();
        //这里不同的设备类型不同的kid
        deviceModel.GetComponent<Bubble>().KID = sB_EnvironmentSurveillance;
        deviceModel.GetComponent<Bubble>().Devices = device;
        deviceModel.GetComponent<Bubble>().DataSet = DeviceNetModel;

        Pro_old _Old = deviceModel.GetComponent<Bubble>().Devices.transform.GetChild(1).gameObject.AddComponent<Pro_old>();
        _Old.blood = deviceModel.GetComponent<Image>();

        deviceModel.name = $"{DeviceNetModel.GetValue("videoName").ToString()}";
        deviceModel.GetComponent<Bubble>().Devices.name = $"{DeviceNetModel.GetValue("videoName").ToString()}";

        //根据名称匹配位置
        string modelName = DeviceNetModel.GetValue("modelName").ToString();
        if (!string.IsNullOrEmpty(modelName))
        {
            if (DevicesList_modelPos[sB_EnvironmentSurveillance].ContainsKey(modelName))
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = DevicesList_modelPos[sB_EnvironmentSurveillance][modelName];
            }
            else
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = new Vector3(0, 1000, 0);
            }
        }
        else
        {
            deviceModel.GetComponent<Bubble>().Devices.transform.position = ConvertGPS.PointGps(DeviceNetModel.GetValue("lon").ToString(), DeviceNetModel.GetValue("lat").ToString());
        }
        return deviceModel;
    }
    private GameObject TryGenerateModel_Person(JObject DeviceNetModel, kDeviceIdentifier sB_PersonSurveillance)
    {
        GameObject deviceModel = null;
        GameObject device = null;
        if (DeviceNetModel == null)
        {
            return null;
        }
        if (ShowHideManager.Instance.showSettingModel.renyuan_model)
        {
            deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.DisplaysDevices());
            device = Instantiate(ModelManager.Instance.Personobj, ModelManager.Instance.DisplaysDevices);//换人员的ModelManager.Instance.Envobj
        }
        else
        {
            deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.HiddenDevices());
            device = Instantiate(ModelManager.Instance.Personobj, ModelManager.Instance.HideDevices);
        }

        deviceModel.transform.GetChild(0).GetComponent<Text>().text = DeviceNetModel.GetValue("name").ToString();
        deviceModel.GetComponent<Bubble>().DevicesID = DeviceNetModel.GetValue("hatId").ToString();
        //这里不同的设备类型不同的kid
        deviceModel.GetComponent<Bubble>().KID = sB_PersonSurveillance;
        deviceModel.GetComponent<Bubble>().Devices = device;


        deviceModel.GetComponent<Bubble>().Devices.transform.GetChild(1).gameObject.AddComponent<Pro_old>();
        deviceModel.GetComponent<Bubble>().Devices.transform.GetChild(1).gameObject.GetComponent<Pro_old>().blood = deviceModel.GetComponent<Image>();

        deviceModel.name = $"{DeviceNetModel.GetValue("name").ToString()}";
        deviceModel.GetComponent<Bubble>().Devices.name = $"{DeviceNetModel.GetValue("name").ToString()}";

        JObject obj = DeviceNetModel.GetValue("info") as JObject;
        if (obj != null)
        {
            string cacheGisX = obj.GetValue("cacheGisX").ToString();
            string cacheGisY = obj.GetValue("cacheGisY").ToString();
            string pointWz = obj.GetValue("pointWz").ToString();

            Vector3 post= ConvertGPS.PointXYZ_method(cacheGisX, cacheGisY, pointWz);
            if (post!=Vector3.zero&&post!=Vector3.one)
            {
                deviceModel.GetComponent<Bubble>().Devices.transform.position = post;
            }
            else
            {
                //给到固定洞口位置
                if (Hangdao_dic.ContainsKey( pointWz))
                {
                   string x= Hangdao_dic[pointWz][0];
                    string y = Hangdao_dic[pointWz][1];
                    deviceModel.GetComponent<Bubble>().Devices.transform.position = ConvertGPS.PointXYZ_method(x, y, pointWz);
                }
                else
                {
                    deviceModel.GetComponent<Bubble>().Devices.transform.position = ConvertGPS.PointXYZ_method("1303.9571", "763.5183", "3890平洞");
                }
            }
        }
        else
        {
            deviceModel.GetComponent<Bubble>().Devices.transform.position = ConvertGPS.PointXYZ_method("1303.9571", "763.5183", "3890平洞");
        }
        Person_Move person_Move = device.AddComponent<Person_Move>();
        person_Move.poersonID = DeviceNetModel.GetValue("personId").ToString();
        //Test
        //列表和轨迹为同一个人测试

        person_Move.StartRequestMove();
        deviceModel.GetComponent<Bubble>().DataSet = DeviceNetModel;
        //deviceModel.GetComponent<Bubble>().Devices.transform.position = ConvertGPS.PointGps(DeviceNetModel.GetValue("lon").ToString(), DeviceNetModel.GetValue("lat").ToString());
        return deviceModel;
    }

    void InitData()
    {
        //DevicesList.Add(kDeviceIdentifier.SB_ProductionSurveillance, new Dictionary<string, GameObject>());
        DevicesList.Add(kDeviceIdentifier.SB_PersonSurveillance, new Dictionary<string, GameObject>());
        DevicesList.Add(kDeviceIdentifier.SB_VideoSurveillance, new Dictionary<string, GameObject>());
        DevicesList.Add(kDeviceIdentifier.SB_EnvironmentSurveillance, new Dictionary<string, GameObject>());
        DevicesList.Add(kDeviceIdentifier.SB_WaterMointer, new Dictionary<string, GameObject>());
        DevicesList.Add(kDeviceIdentifier.SB_JiFangDongShi, new Dictionary<string, GameObject>());

        DevicesList.Add(kDeviceIdentifier.SB_JizhanDX, new Dictionary<string, GameObject>());//气泡
        //DevicesList.Add(kDeviceIdentifier.SB_SlopeSurveillance, new Dictionary<string, GameObject>());
        //DevicesList.Add(kDeviceIdentifier.SB_RainfallSurveillance, new Dictionary<string, GameObject>());
        //DevicesList.Add(kDeviceIdentifier.SB_CrackSurveillance, new Dictionary<string, GameObject>());
        //DevicesList.Add(kDeviceIdentifier.SB_DeviceListDX, new Dictionary<string, GameObject>());

        DevicesList_data.Add(kDeviceIdentifier.SB_EnvironmentSurveillance, new Dictionary<string, JObject>());
        DevicesList_data.Add(kDeviceIdentifier.SB_PersonSurveillance, new Dictionary<string, JObject>());
        DevicesList_data.Add(kDeviceIdentifier.SB_VideoSurveillance, new Dictionary<string, JObject>());
        DevicesList_data.Add(kDeviceIdentifier.SB_WaterMointer, new Dictionary<string, JObject>());
        DevicesList_data.Add(kDeviceIdentifier.SB_JiFangDongShi, new Dictionary<string, JObject>());

        DevicesList_modelPos.Add(kDeviceIdentifier.SB_VideoSurveillance, new Dictionary<string, Vector3>());
        DevicesList_modelPos.Add(kDeviceIdentifier.SB_JizhanDX, new Dictionary<string, Vector3>());
        DevicesList_modelPos.Add(kDeviceIdentifier.SB_EnvironmentSurveillance, new Dictionary<string, Vector3>());
        DevicesList_modelPos.Add(kDeviceIdentifier.SB_WaterMointer, new Dictionary<string, Vector3>());
        DevicesList_modelPos.Add(kDeviceIdentifier.SB_JiFangDongShi, new Dictionary<string, Vector3>());

    }



    void ReadWaterMointerModelPosition()
    {

        string path = GameManager.WaterMointerModelpath;//水质监测
        string datdada = FileTool.Read(path);
        JObject cam_model_ = JToken.Parse(datdada) as JObject;
        JArray area_cam = cam_model_.GetValue("FatherData") as JArray;
        for (int i = 0; i < area_cam.Count; i++)
        {
            JObject item = area_cam[i] as JObject;
            string son_name = item.GetValue("Name").ToString();
            if (son_name == "XZKY123456789000")
            {
                float x = float.Parse(item.GetValue("x").ToString());
                float y = float.Parse(item.GetValue("y").ToString());
                float z = float.Parse(item.GetValue("z").ToString());
                DevicesList_modelPos[kDeviceIdentifier.SB_WaterMointer].Add(son_name, new Vector3(x, y, z));
            }
            else
            {
                float x = float.Parse(item.GetValue("x").ToString());
                float y = float.Parse(item.GetValue("y").ToString());
                float z = float.Parse(item.GetValue("z").ToString());
                DevicesList_modelPos[kDeviceIdentifier.SB_JiFangDongShi].Add(son_name, new Vector3(x, y, z));
            }
           
        }
       

    }

    void ReadVideoModelPosition()
    {

        string path = GameManager.DXCamModelPath;//地下的摄像头
        string datdada = FileTool.Read(path);
        JObject cam_model_ = JToken.Parse(datdada) as JObject;
        JArray area_cam = cam_model_.GetValue("FatherData") as JArray;
        for (int i = 0; i < area_cam.Count; i++)
        {
            JObject item = area_cam[i] as JObject;
            JArray array = item.GetValue("data") as JArray;
            for (int q = 0; q < array.Count; q++)
            {
                JObject itesm = array[q] as JObject;
                string son_name = itesm.GetValue("son_name").ToString();
                float x = float.Parse(itesm.GetValue("x").ToString());
                float y = float.Parse(itesm.GetValue("y").ToString());
                float z = float.Parse(itesm.GetValue("z").ToString());
                DevicesList_modelPos[kDeviceIdentifier.SB_VideoSurveillance].Add(son_name, new Vector3(x, y, z));
            }
        }
        string path1 = GameManager.DSCamModelPath;//地上的摄像头
        string datdada1 = FileTool.Read(path1);
        JObject cam_model1_ = JToken.Parse(datdada1) as JObject;
        JArray area_cam1 = cam_model1_.GetValue("FatherData") as JArray;

        for (int i = 0; i < area_cam1.Count; i++)
        {
            JObject item = area_cam1[i] as JObject;
            string son_name = item.GetValue("Name").ToString();
            float x = float.Parse(item.GetValue("x").ToString());
            float y = float.Parse(item.GetValue("y").ToString());
            float z = float.Parse(item.GetValue("z").ToString());
            DevicesList_modelPos[kDeviceIdentifier.SB_VideoSurveillance].Add(son_name, new Vector3(x, y, z));
        }
    }

    void ReadEnvModelPosition()
    {
        string path = GameManager.EnvModelpath;//环境点位
        string datdada = FileTool.Read(path);
        JObject cam_model_ = JToken.Parse(datdada) as JObject;
        JArray area_cam = cam_model_.GetValue("FatherData") as JArray;
        JObject keys = area_cam[0] as JObject;
        JArray array = keys.GetValue("data") as JArray;
        for (int i = 0; i < array.Count; i++)
        {
            JObject item = array[i] as JObject;
            string son_name = item.GetValue("son_name").ToString();
            float x = float.Parse(item.GetValue("x").ToString());
            float y = float.Parse(item.GetValue("y").ToString());
            float z = float.Parse(item.GetValue("z").ToString());
            DevicesList_modelPos[kDeviceIdentifier.SB_EnvironmentSurveillance].Add(son_name, new Vector3(x, y, z));
        }

    }
    void ReadJizhanPosition()
    {

        string path = GameManager.JizhanModelPath;//jizhan
        string datdada = FileTool.Read(path);
        JObject cam_model_ = JToken.Parse(datdada) as JObject;
        JArray area_cam = cam_model_.GetValue("FatherData") as JArray;
        for (int i = 0; i < area_cam.Count; i++)
        {
            JObject item = area_cam[i] as JObject;
            string son_name = item.GetValue("Name").ToString();
            //float x = float.Parse(item.GetValue("x").ToString());
            //float y = float.Parse(item.GetValue("y").ToString());
            //float z = float.Parse(item.GetValue("z").ToString());
            DevicesList_modelPos[kDeviceIdentifier.SB_JizhanDX].Add(son_name, Vector3.zero);
        }
        GameObject deviceModel = null;
        Transform grandFatherName_trans = ModelManager.Instance.ModelPath_jizhan;
        //生成基站气泡
        foreach (var item in DevicesList_modelPos[kDeviceIdentifier.SB_JizhanDX])
        {
            deviceModel = Instantiate(UIControler.Instance.DeviceBubble(), UIControler.Instance.DisplaysDevices());


            deviceModel.transform.GetChild(0).GetComponent<Text>().text = item.Key.ToString();
            deviceModel.GetComponent<Bubble>().DevicesID = item.Key.ToString();
            //这里不同的设备类型不同的kid
            deviceModel.GetComponent<Bubble>().KID = kDeviceIdentifier.SB_JizhanDX;
            Transform fatherTrans = grandFatherName_trans.Find(item.Key.ToString());
            deviceModel.GetComponent<Bubble>().Devices = fatherTrans.gameObject;
            deviceModel.GetComponent<Bubble>().DataSet = null;

            deviceModel.GetComponent<Bubble>().Devices.gameObject.AddComponent<Pro_old>();
            deviceModel.GetComponent<Bubble>().Devices.gameObject.GetComponent<Pro_old>().blood = deviceModel.GetComponent<Image>();

            deviceModel.name = $"{item.Key.ToString()}";
            deviceModel.GetComponent<Bubble>().Devices.name = $"{item.Key.ToString()}";
            DevicesList[kDeviceIdentifier.SB_JizhanDX].Add(item.Key.ToString(), deviceModel);

        }


    }

    public static Dictionary<string, string[]> Hangdao_dic = new Dictionary<string, string[]>() {
        {"3890平洞",new string[]{ "1303.9571", "763.5183" } },
        {"3900m分段",new string[]{ "358.1061", "623.9803" } },
        {"3910m分段",new string[]{ "375.8655", "630.9917" } },
        {"3920m分段",new string[]{ "392.9255", "634.157" } },
        {"3930m分段",new string[]{ "402.6021", "645.0924" } },
        {"3940m分段",new string[]{ "394.0582", "674.2717" } },
        {"3950m分段",new string[]{ "432.9823", "666.2693" } },
        {"4030斜井",new string[]{ "913.2713", "659.0285" } }

    };



}
