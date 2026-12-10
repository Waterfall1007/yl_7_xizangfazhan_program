using System.Collections;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Global
{
    /// <summary>
    /// 测试模式
    /// </summary>
    public static bool isTest = false;

    public static string ServerIP = "http://112.126.100.149";

    public static string ServerPort = "8300";


    public static string CityName = "山南市";


    public static int siteID = 10;




    public static Dictionary<string, DeviceModelInformation> deviceInfo_Dic
        = new Dictionary<string, DeviceModelInformation>();


    public static Dictionary<string, string> deviceMap = new Dictionary<string, string>()
    {

        {"运矿车","特雷克斯TR50"},
        {"挖掘机","挖掘机"},
	    
	    
	    //运矿矿车2.挖掘机3 钻机 4装载机

    };
    public static Dictionary<string, string> video_type_dic = new Dictionary<string, string>() {

        {"4","摄像机" },
        {"16" ,"AI摄像机"},
        {"32" ,"鹰眼"}
    };
    public static Dictionary<string, string> video_type_dic1 = new Dictionary<string, string>() {

        {"摄像机","4" },
        {"AI摄像机" ,"16"},
        {"鹰眼","32" }
    };

    /// <summary>
    /// http请求方法
    /// </summary>
    /// <value></value>
    public static Dictionary<string, string> HttpUrlMethod = new Dictionary<string, string>();

    // Get an API path; fall back (and remember) when the config sheet has no such key.
    public static string Url(string key, string fallback)
    {
        string v;
        if (HttpUrlMethod.TryGetValue(key, out v) && !string.IsNullOrEmpty(v)) return v;
        HttpUrlMethod[key] = fallback;
        return fallback;
    }
    /// <summary>
    /// 单位集合
    /// </summary>
    /// <value></value>
    public static Dictionary<string, string> UnitsData = new Dictionary<string, string>();


    /// <summary>
	/// 用户author_token
	/// </summary>
	public static string author_token = "";

    /// <summary>
	/// 用户信息
	/// </summary>
	public static UserInfoModel userInfoModel;

    /// <summary>
    /// AppID
    /// </summary>
    public static string AppID = "";





    /// <summary>
    /// 声音 音效 背景音
    /// </summary>
    public static string SystemSettingFilePath = Application.streamingAssetsPath + "/config/SystemSetting.daoyunconfig";

    /// <summary>
    /// 显示设置
    /// </summary>
    public static string ShowSettingFilePath = Application.streamingAssetsPath + "/config/ShowSetting.daoyunconfig";
    #region 001 用户自定义数据
    /// <summary>
    /// 用户自定义数据
    /// ip 安全运行天数 年计划总量 登录日期
    /// </summary>
    public static string CustomSettingFilePath = @Application.streamingAssetsPath + "/CustomConfig.xls";

    /// <summary>
    /// 用户自定义表表名
    /// ip 安全运行天数 年计划总量 登录日期
    /// </summary>
    public static string CustomSheetName = @"CustomConfig";

    /// <summary>
    /// 自定义ip数据文件静态路径
    /// </summary>
    public static string CustomIpFilePath = @Application.streamingAssetsPath + "/ServerIP.xls";
    //自定义ip数据表格文件表名
    public static string CustomIpSheetName = @"ServerIP";

    /// <summary>
    /// 气体表单
    /// </summary>
    public static string CustomIpQT = @Application.streamingAssetsPath + "/QT.xls";
    //气体表单
    public static string CustomIpQTN = @"QT";


    /// <summary>
    /// 系统数据文件静态路径
    /// 安全运行天数 年计划总量 首页简介（视频/图片） 登录日期
    /// </summary>
    public static string SystemDataFilePath = @Application.streamingAssetsPath + "/SystemData.xls";
    //系统数据表格文件表名
    public static string SystemDataSheetName = @"SystemData";

    /// <summary>
    /// 单位
    /// </summary>
    public static string SystemDataUnitsPath = @Application.streamingAssetsPath + "/units.xls";
    //单位
    public static string SystemDataUnitsName = @"units";

    /// <summary>
    /// 记录设备模型数据文件
    /// </summary>
    public static string DeviceInfosFile = @Application.streamingAssetsPath + "/config/DevicesList.daoyunconfig";



    #endregion



    public static byte[] MD5KeyArray = UTF8Encoding.UTF8.GetBytes("20200910DaoyunTech20200910165700");


    public static string CxCameraInfoFile = @Application.streamingAssetsPath + "/config/cam.daoyun";
    /// <summary>
    /// 视频设备编号DeviceType
    /// </summary>
    public static int DeviceType = 4;

    public static string token = "eyJhbGciOiJIUzUxMiJ9.eyJleHAiOjE2OTc4NTI4MDgsInBheWxvYWQiOiJ7XCJhY2NvdW50SWRcIjpcIjkzNzNjMmQzM2M5OTRjNjU4NTZkNGExOTFjYjljODdjXCIsXCJleHRNYXBcIjp7XCJ1c2VySW1hZ2VcIjpcImh0dHA6Ly84LjEzMS4yNDAuMTU4L3p1dWwvb3NzL29zcy9kb3dubG9hZEZpbGVGb3JEaXNrP2ZpbGVJZHM9MTU3OVwiLFwic2l0ZUlkXCI6MTAsXCJzaXRlTmFtZVwiOlwi55-z54Gw55-z55-_5bGx5LiJ57u05Y-v6KeG5YyW5pm66IO9566h5o6n5bmz5Y-wXCIsXCJ1c2VyRW1haWxcIjpcImFiY2RAcXEuY29tXCIsXCJpc0FkbWluXCI6MSxcImxvZ29VcmxcIjpcImh0dHA6Ly84LjEzMS4yNDAuMTU4L3p1dWwvb3NzL29zcy9kb3dubG9hZEZpbGVGb3JEaXNrP2ZpbGVJZHM9MTIyMVwiLFwibGFzdFN0YXR1c1wiOltcIjEzOjQ1OjE0XCIsXCIyMDIzLTA5LTI3XCIsXCIxMjcuMC4wLjFcIl0sXCJ1c2VybmFtZVwiOlwic2l0ZUFkbWluXCJ9LFwibW9iaWxlXCI6XCIxMzgwMDEzODAwMFwiLFwicmVhbG5hbWVcIjpcIuefs-eBsOefs-euoeeQhuWRmFwiLFwidXNlcklkXCI6XCIyXCIsXCJ1c2VyVHlwZVwiOlwiMlwifSJ9.zP_YZ1k916dmUfoZMMBE7zgM3YLe9vcH83fqJOSUdyRBZsvywBDI3DO5oLm93qkIYZ7RkcFujtTD0waf2FUQ3A";
}
