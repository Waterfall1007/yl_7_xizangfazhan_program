using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TwoButtons : MonoBehaviour
{
    public void ShowSafePanel() {
        DataManager.Instance.GetDATA();//获取所有的硬件数据
        UIControler.Instance.Show(Safe_UITitleI.SafePanel);
        //所有通过数据生成的模型
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.安全看板);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.安全看板);

        //弹窗归位为最上层页面
        if (UIControler.Instance.currentTanchuangGame!=null)
        {
            BaseTanchuang baseTanchuang = UIControler.Instance.currentTanchuangGame.GetComponent<BaseTanchuang>();
            if (baseTanchuang != null)
            {
                baseTanchuang.parent.parent.SetSiblingIndex(-1);
            }
        }
        
    }
    public void CloseSafePanel() {
        DataManager.Instance.StopGetData();
       UIControler.Instance.Close(Safe_UITitleI.SafePanel);

    }

    public void showTongXinLianLuoPanel()
    {
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.通信联络);
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.通信联络);


    }

    public void closeTongXinLianLuoPanel()
    {
        ModelController.Instance.showTongXinLianLuoTips(false);
    }




    public void ShowPerson() {
        DataManager.Instance.GetData_person();
        UIControler.Instance.Show(Safe_UITitleI.SafePerson);
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.人员);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.人员);
    }
    public void ClosePerson()
    {
        DataManager.Instance.StopGetData();

        UIControler.Instance.Close(Safe_UITitleI.SafePerson);

    }

    public void ShowVideo()
    {
        DataManager.Instance.GetData_video();

        UIControler.Instance.Show(Safe_UITitleI.SafeVideo);
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.视频);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.视频);
    }
    public void CloseVideo()
    {
        DataManager.Instance.StopGetData();

        UIControler.Instance.Close(Safe_UITitleI.SafeVideo);

    }
    public void ShowEnv()
    {
        DataManager.Instance.GetData_env();

        UIControler.Instance.Show(Safe_UITitleI.SafeEnv);
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.环境);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.环境);
    }
    public void CloseEnv()
    {
        DataManager.Instance.StopGetData();

        UIControler.Instance.Close(Safe_UITitleI.SafeEnv);

    }

    public void showWaterMointer()
    {
        DataManager.Instance.GetData_waterMointer();

        UIControler.Instance.Show(Safe_UITitleI.WaterMoiter);
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.水质监测);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.水质监测);
    }
    public void CloseWaterMointer()
    {
        DataManager.Instance.StopGetData();

       UIControler.Instance.Close(Safe_UITitleI.WaterMoiter);

    }


    public void ShowTongxun()
    {
        UIControler.Instance.Show(Safe_UITitleI.SafeCall);

    }
    public void CloseTongxun()
    {
        UIControler.Instance.Close(Safe_UITitleI.SafeCall);

    }

    public void xiaoJingBtnClick()
    {


    }

    public void fuWeiBtnClick()
    {

    }

}
