using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Twobuttons_shengchanguankong : MonoBehaviour
{
    /// <summary>
    /// 生产管控第一个按钮
    /// </summary>
    public void ShowShengchanPanel() {

        UIControler.Instance.Show(Pro_UITitleI.Gongyiliuchengdonghua);

        //所有通过数据生成的模型
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.生产监控);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.生产监控);
        //弹窗归位为最上层页面
        if (UIControler.Instance.currentTanchuangGame != null)
        {
            BaseTanchuang baseTanchuang = UIControler.Instance.currentTanchuangGame.GetComponent<BaseTanchuang>();
            if (baseTanchuang != null)
            {
                baseTanchuang.parent.parent.SetSiblingIndex(-1);
            }
        }
    }
    /// <summary>
    /// 生产管控第一个按钮
    /// </summary>
    public void CloseShengchanPanel() {
        UIControler.Instance.Close(Pro_UITitleI.Gongyiliuchengdonghua);

    }
}
