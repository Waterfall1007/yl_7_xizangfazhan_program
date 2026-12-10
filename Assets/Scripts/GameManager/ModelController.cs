using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ModelController : MonoBehaviour
{
    public static ModelController Instance;
    ModelManager modelManager;
    private void Awake()
    {
        Instance = this;
        modelManager = GetComponent<ModelManager>();
    }

    public bool ShowModel(Model_Type model_Type, bool isactive) {
        switch (model_Type)
        {
            case Model_Type.倾斜:
                if (modelManager.qingxie_model != null) { modelManager.qingxie_model.SetActive(isactive);
                    return true;
                }
                break;
            case Model_Type.单体化:
                if (modelManager.dantihua_model != null) { modelManager.dantihua_model.SetActive(isactive);
                    return true;
                }
                break;
            case Model_Type.卫星:
                if (modelManager.map_model != null) { modelManager.map_model.SetActive(isactive);
                    return true;
                }
                break;
            case Model_Type.井巷:
                if (modelManager.jinghang_model != null) { modelManager.jinghang_model.SetActive(isactive);
                    return true;
                }
                break;
        }
        return false;
    }

    public void ShowModel_1031Gai(Panel_Type Panel_Type) {
        switch (Panel_Type)
        {
            case Panel_Type.首页:

                //需要显示的倾斜和井巷模型
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(true);
                Huanjing_ModelActive(false);
                Cam_ModelActive(false);
                Person_ModelActive(false);
                Kuangti_ModelActive(false);
                break;
            case Panel_Type.环境:
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(false);
                Huanjing_ModelActive(true);
                Cam_ModelActive(false);
                Person_ModelActive(false);
                Kuangti_ModelActive(false);
                break;
            case Panel_Type.视频:
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(true);
                Huanjing_ModelActive(false);
                Cam_ModelActive(true);
                Person_ModelActive(false);
                Kuangti_ModelActive(false);
                break;
            case Panel_Type.人员:
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(false);
                Huanjing_ModelActive(false);
                Cam_ModelActive(false);
                Person_ModelActive(true);
                Kuangti_ModelActive(false);
                break;
            case Panel_Type.矿体:
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(false);
                Huanjing_ModelActive(false);
                Cam_ModelActive(false);
                Person_ModelActive(false);
                Kuangti_ModelActive(true);
                break;
            case Panel_Type.安全看板:
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(true);
                Huanjing_ModelActive(true);
                Cam_ModelActive(true);
                Person_ModelActive(true);
                Kuangti_ModelActive(false);
                break;
            case Panel_Type.生产监控:

                //需要显示的倾斜和井巷模型
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(true);
                Huanjing_ModelActive(false);
                Cam_ModelActive(false);
                Person_ModelActive(false);
                Kuangti_ModelActive(false);
                break;
            case Panel_Type.通信联络:
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(true);
                Huanjing_ModelActive(false);
                Cam_ModelActive(false);
                Person_ModelActive(false);
                Kuangti_ModelActive(false);

                showTongXinLianLuoTips(true);

                break;
            case Panel_Type.水质监测:
                Hangdao_ModelActive(true);
                Qingxie_ModelActive(true);
                Huanjing_ModelActive(true);
                Cam_ModelActive(false);
                Person_ModelActive(false);
                Kuangti_ModelActive(false);
                break;
            default:
                break;
        }
    }

    public void showTongXinLianLuoTips(bool isShow)
    {
        modelManager.tongXinLianLuoTip2DParent.SetActive(isShow);
        modelManager.tongXinLianLuoTip3DParent.SetActive(isShow);
    }


    void Hangdao_ModelActive(bool isactive) {
        modelManager.jinghang_model.SetActive(isactive);
    }
    void Qingxie_ModelActive(bool isactive)
    {
        modelManager.qingxie_model.SetActive(isactive);
    }
    void Huanjing_ModelActive(bool isactive)
    {
        modelManager.Env_model_pos_parents.SetActive(isactive);
    }
     void Cam_ModelActive(bool isactive)
    {
        modelManager.CamDS_model_pos_parents.SetActive(isactive);
        modelManager.CamDX_model_pos_parents.SetActive(isactive);
    }
     void Person_ModelActive(bool isactive)
    {
        modelManager.person_model_pos_parents.SetActive(isactive);
    }
    void Kuangti_ModelActive(bool isactive)
    {
        modelManager.ModelPath_kuangti.gameObject.SetActive(isactive);
    }
}

public enum Panel_Type { 
    首页,
    环境,
        视频,
        人员,
        矿体,
        安全看板,
        生产监控,
        通信联络,
        水质监测

}
public enum Model_Type { 
倾斜,
单体化,
卫星,
井巷,
环境模型,
摄像机DS模型,
摄像机DX模型

}