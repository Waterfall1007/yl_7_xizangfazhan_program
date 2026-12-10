using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ModelManager :MonoBehaviour
{
    public static ModelManager Instance;
    private void Awake()
    {
        Instance = this;
    }
    public GameObject Envobj;
    public GameObject Videoobj;
    public GameObject Personobj;

    public Transform DisplaysDevices;

    public Transform HideDevices;


    public Transform ModelPath_hangdao;
    public Transform ModelPath_jizhan;
    public Transform ModelPath_kuangti;

    public GameObject CreateGame;
    public GameObject positions;


    public GameObject qingxie_model;
    public GameObject dantihua_model;
    public GameObject map_model;
    public GameObject jinghang_model;

    public GameObject video_model_pos_parent;
    public GameObject Env_model_pos_parent;

    //根据各个模块显示不同模型，人员只显示人员，首页就显示倾斜和巷道--根据2023-10-30修改
    /// <summary>
    /// 2023-10-30人员的读卡器和基站模型
    /// </summary>
    public GameObject person_model_pos_parents;//人员的读卡器和基站模型
    /// <summary>
    /// 2023-10-30环境模型基站模型
    /// </summary>
    public GameObject Env_model_pos_parents;//环境模型

    /// <summary>
    /// 2023-10-30地上摄像机模型
    /// </summary>
    public GameObject CamDS_model_pos_parents;//地上摄像机模型

    /// <summary>
    /// 2023-10-30地下摄像机模型
    /// </summary>
    public GameObject CamDX_model_pos_parents;//地下摄像机模型
    /// <summary>
    /// 2023-10-30矿体模型
    /// </summary>
    public GameObject Kuangti_model_pos_parents;//地下摄像机模型



    public GameObject tongXinLianLuoTip3DParent;//通信联络系统Tip点位
    public GameObject tongXinLianLuoTip2DParent;




}
