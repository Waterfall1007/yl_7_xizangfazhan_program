using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using DG.Tweening;
using LitJson;
using static UnityEngine.UI.InputField;
using System;

public class StartSceneController : MonoBehaviour
{
    public static StartSceneController _instance;

    public InputField username;

    public InputField password;

    public GameObject LoginPanel;

    public SceneManagerS sceneManager;
    public Text TextManager;

    public string ScenceName = "";

    public string testLoginOKJson;


    public void Yway()
    {
        password.contentType = ContentType.Password;
        password.Select();
    }
    public void Xway()
    {
        password.contentType = ContentType.Standard;
        password.Select();
    }

    //关闭
    public void QuitGame()
    {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#else
     Application.Quit();
#endif
    }
    private void Awake()
    {
        Screen.SetResolution(3096, 1204, true);
        string[,] arr = FileTools.ReadXlsToArr(Global.CustomIpFilePath, Global.CustomIpSheetName);//获取表格数据
        //Debug.Log(arr[0, 0] + "|" + arr[0, 1]);
      // Global.HttpUrlMethod.Add(arr[4, 0], arr[4, 1]);
      // Global.HttpUrlMethod.Add(arr[5, 0], arr[5, 1]);

        DataWay();
        username.text = arr[3, 0];
        password.text = arr[3, 1];
        Screen.sleepTimeout = SleepTimeout.NeverSleep;

        if (_instance == null)
        {
            _instance = this;
        }
        else if (_instance != this)
        {
            Destroy(gameObject);
        }
        StartTweenOver();
    }
    /// <summary>
    /// 加载ip表格等
    /// </summary>
    void DataWay()
    {
        string[,] arr = FileTools.ReadXlsToArr(Global.CustomIpFilePath, Global.CustomIpSheetName);//获取表格数据
                                                                                                  // Debug.Log(arr[0, 0] + "|" + arr[0, 1]+ "|" +arr.Length);

        for (int i = 4; i < arr.Length; i++)
        {
            try
            {
                Global.HttpUrlMethod.Add(arr[i, 0], arr[i, 1]);
            }
            catch (Exception)
            {
                break;

            }


        }
        string[,] ar = FileTools.ReadXlsToArr(Global.SystemDataUnitsPath, Global.SystemDataUnitsName);//获取表格数据

        Debug.Log(ar[0, 0] + "|" + ar[0, 1] + "|" + ar.Length);


        for (int i = 6; i < ar.Length; i++)
        {
            try
            {
                Global.UnitsData.Add(ar[i, 0], ar[i, 1]);
            }
            catch (Exception e)
            {
                break;

            }


        }

    }
    /// <summary>
    /// 开始动画结束 走开始场景流程
    /// </summary>
    public void StartTweenOver()
    {
        //流程1 加载IP地址


        loadIpConfig();
    }

    /// <summary>
    /// 开始加载IP地址
    /// </summary>
    private void loadIpConfig()
    {
        string[,] arr = FileTools.ReadXlsToArr(Global.CustomIpFilePath, Global.CustomIpSheetName);//获取表格数据

        // Debug.Log($"加载的ip地址: {arr[0, 1]}");
        Global.ServerIP = @"http://" + arr[0, 1];//为ip赋值


    }

    private void Start()
    {
        loadIpSuccess();

    }

    /// <summary>
    /// 加载IP地址成功
    /// </summary>  
    private void loadIpSuccess()
    {
        //流程2 登录


       // LoginPanel.GetComponent<DOTweenAnimation>().DOPlayForwardAllById("Login");
    }

    /// <summary>
    /// 加载IP地址失败
    /// </summary>
    /// <param name="msg">失败原因</param>
    private void loadIpFail(string msg)
    {
        StartConsole._instance.printError(msg);

    }

    public void showLoginPanel()
    {

    }

    /// <summary>
    /// 当登录按钮点击
    /// </summary>
    public void OnLogin()
    {
        string user = username.text;
        string pass = password.text;
        if (user.Length <= 0 || pass.Length <= 0)
        {
            TextManager.gameObject.SetActive(true);
            TextManager.text = "账号密码不能为空";
        }
        else
        {
            TextManager.gameObject.SetActive(false);
            UserInfoModel userInfoModel = new UserInfoModel();

            //Debug.Log(Global.isTest);

            userInfoModel.loginData.passWord = pass;
            userInfoModel.loginData.userName = user;
#if UNITY_EDITOR
            onLoginSuccess(testLoginOKJson);
#else
            string loginData = LitJson.JsonMapper.ToJson(userInfoModel.loginData);

            Debug.Log(Global.ServerIP + Global.HttpUrlMethod["Login"]);
            HTTPController._instance.GetHttpRequest(Global.ServerIP + Global.HttpUrlMethod["Login"]
                , true, loginData, onLoginSuccess);

            Debug.Log("\n用户名 ： " + user + "\n密码 ： " + pass);
#endif
            }




    }


    /// <summary>
    /// 登录成功
    /// </summary>
    /// <param name="data"></param>
    public void onLoginSuccess(string data)
    {
        Global.userInfoModel = JsonMapper.ToObject<UserInfoModel>(data);

        Global.author_token = Global.userInfoModel.data.author_token;
        sceneManager.transform.parent.gameObject.SetActive(true);
        //LoginPanel.SetActive(false);
        getAppIDSuccess();
        // LoadScene("Main");
        LoginPanel.GetComponent<DOTweenAnimation>().DOPlayBackwardsAllById("Login");
        ////获取AppID
        //HTTPController._instance.GetHttpRequest(Global.ServerIP + Global.HttpUrlMethod["GetAppID"]
        //    , "siteId=" + Global.userInfoModel.data.siteId, getAppIDSuccess);

    }

    public void getAppIDSuccess()
    {

        // 加载设备模型
        DeviceModelInfoList deviceModelInfoList = LoadDevice();
        if (deviceModelInfoList == null) Debug.Log("加载设备模型失败.....");
        else
            foreach (DeviceModelInformation o in deviceModelInfoList.deviceModelInformations)
            {
                if (!Global.deviceInfo_Dic.ContainsKey(o.deviceName))
                {
                    Global.deviceInfo_Dic.Add(o.deviceName, o);
                }
            }

        LoginPanel.GetComponent<DOTweenAnimation>().DOPlayBackwardsAllById("Login");

        LoadScene(ScenceName);
    }

    /// <summary>
    /// 加载设备模型
    /// </summary>
    /// <returns></returns>
    private DeviceModelInfoList LoadDevice()
    {
        string readConfigFile = FileTools.ReadConfigFile(Global.DeviceInfosFile);//读取设备信息

        Debug.Log($"读取的设备信息数据:  data ===> \n {readConfigFile}");

        DeviceModelInfoList deviceModelInfoList = JsonMapper.ToObject<DeviceModelInfoList>(readConfigFile);

        return deviceModelInfoList;
    }


    /// <summary>
    /// 加载场景
    /// </summary>
    /// <param name="sceneName">场景名字</param>
    public void LoadScene(string sceneName)
    {
        sceneManager.gameObject.SetActive(true);
        sceneManager.ChangeScene(sceneName);
    }
 
}
