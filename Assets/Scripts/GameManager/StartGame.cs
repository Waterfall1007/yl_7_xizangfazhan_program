using LitJson;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class StartGame : MonoBehaviour
{
    public static StartGame Instance;
    public delegate void StartGame_m();
    public StartGame_m StartGame_M;
    public static SystemSettingModel SystemSetting = new SystemSettingModel();
    public  void Awake()
    {
        Instance = this;

        ReadSystem();
    }

    void ReadSystem() {

        //读取系统配置
        SystemSetting = ReadData();

    }

    public SystemSettingModel ReadData()
    {
        string data = "";

        data = FileTools.ReadConfigFile(Global.SystemSettingFilePath);

        Debug.Log("data ===> \n" + data);

        SystemSettingModel settingModel = JsonMapper.ToObject<SystemSettingModel>(data);

        //Debug.Log("systemSetting.AudioVolume ===> " + settingModel.AudioVolume);

        return settingModel;
    }
    public void WriteData(SystemSettingModel settingModel)
    {
        if (settingModel == null) return;

        string settingData = JsonMapper.ToJson(settingModel);
        //Debug.Log("写入配置数据到文件: "+settingData);

        FileTools.SaveConfigFile(Global.SystemSettingFilePath, settingData);
    }
    public ShowSettingModel ReadShowSetting() {
        string data = "";

        data = FileTools.ReadConfigFile(Global.ShowSettingFilePath);
        ShowSettingModel settingModel = JsonMapper.ToObject<ShowSettingModel>(data);
        return settingModel;
    }

    public void WriteShowSetting(ShowSettingModel showSettingModel) {
        if (showSettingModel == null) return;
        string setting = JsonMapper.ToJson(showSettingModel);
        FileTools.SaveConfigFile(Global.ShowSettingFilePath, setting);
    }

    private void OnEnable()
    {
        StartGame_M += () =>
        {
            Camera.main.GetComponent<CameraFocus>().FocusTarget();
        };
    }
    void Start()
    {
        StartGame_M.Invoke();
    }
    private void OnDisable()
    {
        StartGame_M -= () =>
        {
            Camera.main.GetComponent<CameraFocus>().FocusTarget();
        };
    }
}
