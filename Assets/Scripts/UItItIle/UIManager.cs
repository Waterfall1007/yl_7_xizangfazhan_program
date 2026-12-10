using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class UIManager : MonoBehaviour
{
    public Transform titlesParent;
    public Transform tsystemParent;

    public Canvas canvas;

    [Header("toptitle所加载的panel")]
    public GameObject shouye_panel;
    public GameObject ziyuanshuzihua_panel;
    public GameObject shujupingtai_panel;

    [Header("弹窗的预制体")]
    public GameObject Tanchuang_Env;
    public GameObject Tanchuang_Video;
    public GameObject Tanchuang_Person;
    public GameObject Tanchuang_PersonHistory;
    public GameObject Tanchuang_WaterMointer;
    public GameObject Tanchuang_JiFangDongShiMointer;

    [Header("二级按钮生成的预制体（视频、人员、环境等）")]
    public GameObject TwoPanel_SafePanel;
    public GameObject TwoPanel_Env;
    public GameObject TwoPanel_Video;
    public GameObject TwoPanel_Person;
    public GameObject TwoPanel_SafeCall;
    public GameObject TwoPanel_WaterMointer;

    public GameObject system_perfab;
    //显示的设备UI集合
    public Transform DisplaysDevices;
    //隐藏的设备UI集合
    public Transform HiddenDevices;

    //所有设备共用气泡
    public GameObject DevicesBubble;
    public GameObject PersonBubble;
    public GameObject WaterMointerBubble;

    public Sprite[] sprites_bubble_0;//0视频1环境2人员3基站
    public Sprite[] sprites_bubble_1;
    public Sprite[] sprites_bubble_2;
    public Sprite[] sprites_bubble_3;

}

public enum Title_Top { 
shouye,
shuzihua,
anquanjicheng,
shujujicheng,
shengchanguankong,
juecekanban

}
