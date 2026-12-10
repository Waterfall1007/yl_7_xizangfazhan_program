using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
public class TOPTitle : MonoBehaviour
{
    public GameObject anquanpingtai;
    public GameObject shengchanguankong;
    public void ShowShouye() {
        /*
        if (shouye != null)
        {
            shouye?.GetComponent<PanelBase>().Show(() =>
            {
                shouye?.SetActive(true);
            });
        }*/
        UIControler.Instance.Show(Title_Top.shouye);
        //只留倾斜和巷道模型
        ModelController.Instance.ShowModel_1031Gai(Panel_Type.首页);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.首页);
    }
    public void CloseShouye()
    {
        /*
        if (shouye!=null)
        {
            shouye?.GetComponent<PanelBase>().Close(()=>
            {
                shouye?.SetActive(false);
            });
        }*/
        UIControler.Instance.Close(Title_Top.shouye);
    }

    public void Showziyuanshuzihua()
    {
        //if (ziyuanshuzi != null)
        //{
        //    ziyuanshuzi?.GetComponent<PanelBase>().Show(() =>
        //    {
        //        ziyuanshuzi?.SetActive(false);
        //    });
        //   
        //}
        UIControler.Instance.Show(Title_Top.shuzihua);

        ModelController.Instance.ShowModel_1031Gai(Panel_Type.矿体);
        UIControler.Instance.ShowUI_1031Gai(Panel_Type.矿体);
    }
    public void Closeziyuanshuzihua()
    {
       // if (ziyuanshuzi != null)
       // {
       //     ziyuanshuzi?.GetComponent<PanelBase>().Close(() =>
       //     {
       //         ziyuanshuzi?.SetActive(false);
       //     });
       // }
        UIControler.Instance.Close(Title_Top.shuzihua);
    }

    public void Showanquanjicheng()
    {
        if (anquanpingtai != null)
        {
            anquanpingtai?.SetActive(true);
            GameObject game=  anquanpingtai.transform.GetChild(0).gameObject;
            ButtonManager buttonManager= game.GetComponent<ButtonManager>();
            buttonManager.isSelectedState = false;
            buttonManager.OnClick(game);
        }
       
    }
    public void Closeanquanjicheng()
    {
        if (anquanpingtai != null)
        {
            anquanpingtai?.SetActive(false);
            DataManager.Instance.StopGetData();

        }

        //增加类似二级按钮直接点击出现的可直接用这套。具体实现自己去写，格式和这个类似
        Safe_UITitleI safe_UITitle = new Safe_UITitleI();
        //int count= typeof(Safe_UITitleI).GetFields(BindingFlags.Public).Length;
        int count = Enum.GetName(safe_UITitle.GetType(), safe_UITitle).Length;
        for (int i = 0; i< count; i++)
        {
            UIControler.Instance.Close((Safe_UITitleI)i);
        }
      
    }
    public void ShowSshengchanguankong() {
        //shengchanguankong
        if (shengchanguankong != null)
        {
            shengchanguankong?.SetActive(true);
           GameObject game = shengchanguankong.transform.GetChild(0).gameObject;
           //生产管控暂时不能点击
            ButtonManager buttonManager = game.GetComponent<ButtonManager>();
            buttonManager.isSelectedState = false;
            buttonManager.OnClick(game);
        }
    }

    public void CloseSshengchanguankong() {
        if (shengchanguankong != null)
        {
            shengchanguankong?.SetActive(false);
        }
        //增加类似二级按钮直接点击出现的可直接用这套。具体实现自己去写，格式和这个类似
        Pro_UITitleI safe_UITitle = new Pro_UITitleI();
        //int count= typeof(Safe_UITitleI).GetFields(BindingFlags.Public).Length;
        int count = Enum.GetName(safe_UITitle.GetType(), safe_UITitle).Length;
        for (int i = 0; i < count; i++)
        {
            UIControler.Instance.Close((Pro_UITitleI)i);
        }
    }

    public void ShowJuecekanban() { }

    public void CloseJuecekanban() { }
    public void Showshujujicheng()
    {
        // if (shuzishengcheng != null)
        // {
        //     shuzishengcheng?.SetActive(true);
        // }
        UIControler.Instance.Show(Title_Top.shujujicheng);
    }
    public void Closeshujujicheng()
    {
        // if (shuzishengcheng != null)
        // {
        //     shuzishengcheng?.SetActive(false);
        // }
        UIControler.Instance.Close(Title_Top.shujujicheng);
    }

    public void OpenStstem()
    {
        // if (shuzishengcheng != null)
        // {
        //     shuzishengcheng?.SetActive(false);
        // }
        if (sys==null)
        {
            sys = UIControler.Instance.ShowSystemPanel();
        }
    }
    GameObject sys=null;
}
