using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class GameManager
{
    public static float SystemSettingAudioVolume = 100;

    public static string ModelPath = Application.streamingAssetsPath + "/ModelInfo.json";
    public static string LingdaoPath = Application.streamingAssetsPath + "/下井人员配置/人员领导.txt";
    public static string KuangtiModelPath = Application.streamingAssetsPath + "/KuangtiModelInfo.json";
    public static string JizhanModelPath = Application.streamingAssetsPath + "/基站model.json";
    public static string DSCamModelPath = Application.streamingAssetsPath + "/地上摄像机model.json";
    public static string DXCamModelPath = Application.streamingAssetsPath + "/摄像机model.json";//地下摄像头model
    public static string JizhanInfo = Application.streamingAssetsPath + "/网络通讯信息.csv";
    public static string EnvModelpath = Application.streamingAssetsPath + "/环境Model点位.json";
    public static string WaterMointerModelpath = Application.streamingAssetsPath + "/水质监测Model.json";

    //test
    public static string TestJson = Application.streamingAssetsPath + "/数据测试.json";
    public static string TestPersonListJson = Application.streamingAssetsPath + "/人员列表.json";
    public static string TestdataJson = Application.streamingAssetsPath + "/testdata.json";
    public static string TestPersonJson = Application.streamingAssetsPath + "/历史轨迹测试.json";
    public static string TestPersonJson1 = Application.streamingAssetsPath + "/新的定位数据.json";
    public static string Testbaojing = Application.streamingAssetsPath + "/报警测试.json";//
    public static string Safe_zhuangtaitongji = Application.streamingAssetsPath + "/设备状态统计.json";// 
    public static string Safe_shishijiance = Application.streamingAssetsPath + "/报警实时监测.json";// 
    public static string ENVHistorybaojing = Application.streamingAssetsPath + "/环境_历史报警次数统计.json";
    public static string ENVshishizhuangtaitongji = Application.streamingAssetsPath + "/环境实时状态统计.json";
    public static string ENV_List = Application.streamingAssetsPath + "/环境列表.json";
    public static string ENV_site = Application.streamingAssetsPath + "/环境单个基站信息.json";
    public static string ENV_baojingjiance = Application.streamingAssetsPath + "/环境报警监测.json";
    public static string ENV_siteListInfos = Application.streamingAssetsPath + "/环境站点列表.json";
    public static string Video_ListInfos = Application.streamingAssetsPath + "/视频列表.json";
    public static string Video_Shipinqiang = Application.streamingAssetsPath + "/测试下墙视频列表.json";
    public static string People_GPSRefushTime = Application.streamingAssetsPath + "/环境看板刷新时间/GPSRefushTime.json";
    public static string WaterMointer_List = Application.streamingAssetsPath + "/水质监测列表.json";
    public static string JiFangDongShi_List = Application.streamingAssetsPath + "/机房硐室列表.json";

    public static int Fisttimeone = -60;
    public static int Fisttimetwo = -5;
    public static float Sencondtimeone = 0;
    public static float Sencondtimetwo = 0;

   
}                          
                          
                          