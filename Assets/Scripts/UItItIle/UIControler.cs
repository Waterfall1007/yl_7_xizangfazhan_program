using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class UIControler : MonoBehaviour
{
    private UIManager uiManager;
    public static UIControler Instance;
    //toptitle的预制体集合
    public Dictionary<Title_Top, GameObject> ferfabs = new Dictionary<Title_Top, GameObject>();

    public GameObject currentTitleGame;
    public Title_Top _Top = Title_Top.shouye;
   /* [Header("弹窗的")]*/
    public Dictionary<kDeviceIdentifier, GameObject> Tanchuang_ferfabs = new Dictionary<kDeviceIdentifier, GameObject>();


    public Dictionary<Safe_UITitleI, GameObject> safe_ferfabs = new Dictionary<Safe_UITitleI, GameObject>();//安全继承平台的panel
    public Dictionary<Pro_UITitleI, GameObject> pro_ferfabs = new Dictionary<Pro_UITitleI, GameObject>();//生产管控的panel

    public GameObject currentSafeGame = null;

    public Safe_UITitleI safe_ = Safe_UITitleI.SafeVideo;

    public Pro_UITitleI Proe_ = Pro_UITitleI.Gongyiliuchengdonghua;

    public GameObject currentTanchuangGame = null;
    public  void Awake()
    {
        Instance = this;
        Screen.SetResolution(3096,1204,true);
        uiManager = GetComponent<UIManager>();
        InitToppanel();
        InitTwoPanel();
        InitTanchuangPrefab();
    }
    public GameObject WaterDeviceBubble()
    {
        return uiManager.WaterMointerBubble;
    }
    public GameObject DeviceBubble() {
        return uiManager.DevicesBubble;
    }
    public GameObject PersonBubble()
    {
        return uiManager.PersonBubble;
    }
    public Transform DisplaysDevices()
    {
        return uiManager.DisplaysDevices;
    }
    public Transform HiddenDevices()
    {
        return uiManager.HiddenDevices;
    }
    void InitToppanel() {

        ferfabs.Add(Title_Top.shouye, uiManager.shouye_panel);
        ferfabs.Add(Title_Top.shuzihua, uiManager.ziyuanshuzihua_panel);
        ferfabs.Add(Title_Top.shujujicheng, uiManager.shujupingtai_panel);
    }

    private void InitTwoPanel()
    {
        safe_ferfabs.Add(Safe_UITitleI.SafePanel, uiManager.TwoPanel_SafePanel);
        safe_ferfabs.Add(Safe_UITitleI.SafeEnv, uiManager.TwoPanel_Env);
        safe_ferfabs.Add(Safe_UITitleI.SafePerson, uiManager.TwoPanel_Person);
        safe_ferfabs.Add(Safe_UITitleI.SafeVideo, uiManager.TwoPanel_Video);
        safe_ferfabs.Add(Safe_UITitleI.SafeCall, uiManager.TwoPanel_SafeCall);
        safe_ferfabs.Add(Safe_UITitleI.WaterMoiter, uiManager.TwoPanel_WaterMointer);

    }

    public Sprite Get_Bubble_sprites( int type,int index) {
        if (type==0)
        {
            return uiManager.sprites_bubble_0[index];
        }
        else if (type == 1)
        {
            return uiManager.sprites_bubble_1[index];
        }
        else if (type == 2)
        {
            return uiManager.sprites_bubble_2[index];
        }
        else if (type ==3)
        {
            return uiManager.sprites_bubble_3[index];
        }
        return null;
    }
    public void Show(Safe_UITitleI titleI)
    {
        safe_ = titleI;
        if (currentSafeGame == null)
        {
            if (safe_ferfabs.ContainsKey(titleI))
            {
                currentSafeGame = Instantiate(safe_ferfabs[titleI], uiManager.titlesParent);
                currentSafeGame.GetComponent<UIInterface>().Show(null);
            }
        }
        else
        {
            Close(titleI);
        }
    }
    public void Close(Safe_UITitleI titleI)
    {
        if (safe_ == titleI)
        {
            if (currentSafeGame != null)
            {
                currentSafeGame.GetComponent<UIInterface>().Close(() =>
                {
                    Destroy(currentSafeGame);
                    currentSafeGame = null;
                });

            }
        }
    }


    public void Show(Pro_UITitleI titleI)
    {
        Proe_ = titleI;
        if (currentSafeGame == null)
        {
            if (pro_ferfabs.ContainsKey(titleI))
            {
                currentSafeGame = Instantiate(pro_ferfabs[titleI], uiManager.titlesParent);
                currentSafeGame.GetComponent<UIInterface>().Show(null);
            }
        }
        else
        {
            Close(titleI);
        }
    }
    public void Close(Pro_UITitleI titleI)
    {
        if (Proe_ == titleI)
        {
            if (currentSafeGame != null)
            {
                currentSafeGame.GetComponent<UIInterface>().Close(() =>
                {
                    Destroy(currentSafeGame);
                    currentSafeGame = null;
                });

            }
        }
    }
    public void Show(Title_Top titleI)
    {
        _Top = titleI;
        if (currentTitleGame == null)
        {
            if (ferfabs.ContainsKey(titleI))
            {
                currentTitleGame = Instantiate(ferfabs[titleI], uiManager.titlesParent);
                currentTitleGame.GetComponent<UIInterface>().Show(null);
            }
        }
        else
        {
            Close(titleI);
        }
    }

    public void Close(Title_Top titleI)
    {
        if (_Top == titleI)
        {
            if (currentTitleGame != null)
            {
                currentTitleGame.GetComponent<UIInterface>().Close(() =>
                {
                    Destroy(currentTitleGame);
                    int creates = ModelManager.Instance.CreateGame.transform.childCount;
                    if (creates!=0)
                    {
                        for (int i = 0; i < creates; i++)
                        {
                            Destroy(ModelManager.Instance.CreateGame.transform.GetChild(i).gameObject);
                        }
                    }
                    currentTitleGame = null;
                });

            }
        }
    }
    void InitTanchuangPrefab()
    {
        Tanchuang_ferfabs.Add(kDeviceIdentifier.SB_EnvironmentSurveillance, uiManager.Tanchuang_Env);
        Tanchuang_ferfabs.Add(kDeviceIdentifier.SB_VideoSurveillance, uiManager.Tanchuang_Video);
        Tanchuang_ferfabs.Add(kDeviceIdentifier.SB_PersonSurveillance, uiManager.Tanchuang_Person);
        Tanchuang_ferfabs.Add(kDeviceIdentifier.SB_PersonHistory, uiManager.Tanchuang_PersonHistory);
        Tanchuang_ferfabs.Add(kDeviceIdentifier.SB_WaterMointer, uiManager.Tanchuang_WaterMointer);
        Tanchuang_ferfabs.Add(kDeviceIdentifier.SB_JiFangDongShi, uiManager.Tanchuang_JiFangDongShiMointer);


    }
    public GameObject Show(kDeviceIdentifier _UITitleI)
    {
        if (currentTanchuangGame!=null)
        {
            Destroy(currentTanchuangGame);
        }
        if (Tanchuang_ferfabs.ContainsKey(_UITitleI))
        {
            currentTanchuangGame = Instantiate(Tanchuang_ferfabs[_UITitleI], uiManager.titlesParent);
            currentTanchuangGame.GetComponent<UIInterface>().Show(null);
            return currentTanchuangGame;
        }
        return null;
    }
    public GameObject Show_history(kDeviceIdentifier _UITitleI)
    {
       
        return  Instantiate(Tanchuang_ferfabs[_UITitleI], uiManager.titlesParent);
    }
    public GameObject ShowSystemPanel() {
        GameObject sys=  Instantiate(uiManager.system_perfab,uiManager.tsystemParent);
      
        return sys;
    }
    public Panel_Type panel_Type=Panel_Type.首页;
    public void ShowUI_1031Gai(Panel_Type Panel_Type) {
        this.panel_Type = Panel_Type;
        switch (Panel_Type)
        {
            case Panel_Type.首页:
                Huanjing_UIActive(false);
                Person_UIActive(false);
                Video_UIActive(false);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.环境:
                Huanjing_UIActive(true);
                Person_UIActive(false);
                Video_UIActive(false);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.视频:
                Huanjing_UIActive(false);
                Person_UIActive(false);
                Video_UIActive(true);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.人员:
                Huanjing_UIActive(false);
                Person_UIActive(true);
                Video_UIActive(false);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.矿体:
                Huanjing_UIActive(false);
                Person_UIActive(false);
                Video_UIActive(false);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.安全看板:
                Huanjing_UIActive(true);
                Person_UIActive(true);
                Video_UIActive(true);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.生产监控:
                Huanjing_UIActive(false);
                Person_UIActive(false);
                Video_UIActive(false);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.通信联络:
                Huanjing_UIActive(false);
                Person_UIActive(false);
                Video_UIActive(false);
                WaterMointer_UIActive(false);

                break;
            case Panel_Type.水质监测:
                WaterMointer_UIActive(true);
                Huanjing_UIActive(false);
                Person_UIActive(false);
                Video_UIActive(false);

                break;
            default:
                break;
        }
    }
    void Huanjing_UIActive(bool isactive) {
      Dictionary<string,GameObject>  Envlist= DataManager.Instance.DevicesList[kDeviceIdentifier.SB_EnvironmentSurveillance];
        if (isactive)
        {
            foreach (var item in Envlist)
            {
                item.Value.transform.SetParent(DisplaysDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(true);
            }
        }
        else
        {
            foreach (var item in Envlist)
            {
                item.Value.transform.SetParent(HiddenDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(false);
            }
        }


    }
    void WaterMointer_UIActive(bool isactive)
    {
        Dictionary<string, GameObject> Envlist = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_WaterMointer];
        Dictionary<string, GameObject> jfianglist = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_JiFangDongShi];

        if (isactive)
        {
            foreach (var item in Envlist)
            {
                item.Value.transform.SetParent(DisplaysDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(true);
            }
            foreach (var item in jfianglist)
            {
                item.Value.transform.SetParent(DisplaysDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(true);
            }
        }
        else
        {
            foreach (var item in Envlist)
            {
                item.Value.transform.SetParent(HiddenDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(false);
            }
            foreach (var item in jfianglist)
            {
                item.Value.transform.SetParent(HiddenDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(false);
            }
        }


    }
    void Person_UIActive(bool isactive)
    {
        Dictionary<string, GameObject> Envlist = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_PersonSurveillance];
        if (isactive)
        {
            foreach (var item in Envlist)
            {
               Newtonsoft.Json.Linq.JObject keys= item.Value.GetComponent<Bubble>().DataSet;
                if (keys.GetValue("isOnline").ToString()=="1")
                {
                    item.Value.transform.SetParent(DisplaysDevices());
                  Person_Move person_Move=  item.Value.GetComponent<Bubble>().Devices.GetComponent<Person_Move>();
                    person_Move.zu001?.SetActive(true);
                }
              
            }
        }
        else
        {
            foreach (var item in Envlist)
            {
                Newtonsoft.Json.Linq.JObject keys = item.Value.GetComponent<Bubble>().DataSet;
                if (keys.GetValue("isOnline").ToString() == "1") {
                    item.Value.transform.SetParent(HiddenDevices());
                    item.Value.GetComponent<Bubble>().Devices.GetComponent<Person_Move>().zu001?.SetActive(false);
                }
                    
            }
        }
    }
    void Video_UIActive(bool isactive)
    {
        Dictionary<string, GameObject> Envlist = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_VideoSurveillance];
        if (isactive)
        {
            foreach (var item in Envlist)
            {
                item.Value.transform.SetParent(DisplaysDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(true);
            }
        }
        else
        {
            foreach (var item in Envlist)
            {
                item.Value.transform.SetParent(HiddenDevices());
                item.Value.GetComponent<Bubble>().Devices.SetActive(false);
            }
        }
    }

    
}

