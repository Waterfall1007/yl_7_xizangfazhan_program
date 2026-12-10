using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class ItemPanelBase : MonoBehaviour
{
    public kDeviceIdentifier KID;
    private List<ItemPanelBase> childList;//子物体集合
    [HideInInspector]
    public Button downArrow;//下箭头按钮
    public Sprite down, right, dot;
    public bool isOpen { get; set; }//子物体开启状态
    private Vector2 startSize;//起始大小
    public Toggle toggle;

    public GameObject game_sctive;

    public bool person_online=true;

    public bool isTitle;//是否标题
    public void childListClse()
    {
        childList.Clear();
    }


    private void Awake()
    {
        childList = new List<ItemPanelBase>();
        downArrow = this.transform.Find("ContentPanel/ArrowButton").GetComponent<Button>();
        downArrow.onClick.AddListener(() =>
        {
            if (isOpen)
            {
                CloseChild();
                isOpen = false;
            }
            else
            {
                OpenChild();
                isOpen = true;
            }
        });
        startSize = this.GetComponent<RectTransform>().sizeDelta;
        isOpen = true;

        toggle = this.transform.Find("ContentPanel/Toggle").GetComponent<Toggle>();

        if (kDeviceIdentifier.SB_VideoSurveillance == KID || kDeviceIdentifier.SB_JizhanDX == KID||kDeviceIdentifier.SB_EnvironmentSurveillance==KID)
        {
            toggle.onValueChanged.AddListener((bool isOn) => { OnToggleClick_video(toggle, isOn); });
        }
        else if (kDeviceIdentifier.SB_PersonSurveillance == KID)
        {
            toggle.onValueChanged.AddListener((bool isOn) => { OnToggleClick_Person(toggle, isOn); });
        }
        else if (KID==kDeviceIdentifier.SB_Model_NoPosition)
        {
            toggle.onValueChanged.AddListener((bool isOn) => { OnToggleClick(toggle, isOn); });
        }
        else
        {
            toggle.onValueChanged.AddListener((bool isOn) => { OnToggleClick(toggle, isOn); });
        }

    }

    public void OnToggleClick_Person(Toggle toggle, bool isOn)
    {
        //需要判断人员在不在线,在线的可以这么操作，不在线的不需要操作

        if (isOn)
        {
            foreach (var item in toggle.transform.parent.parent.GetComponentsInChildren<Toggle>(true))
            {
                item.isOn = true;
                //显示气泡
                GameObject game = item.transform.parent.parent.GetComponent<ItemPanel>().game_sctive;
                //在线
                if (game != null)//是null是一级标题
                {
                   if (game.GetComponent<Bubble>().DataSet.GetValue("isOnline").ToString() == "1")
                   {
                     game.transform.SetParent(UIControler.Instance.DisplaysDevices());
                   }
                }
            }
        }
        else
        {
            foreach (var item in toggle.transform.parent.parent.GetComponentsInChildren<Toggle>(true))
            {
                item.isOn = false;
                //关闭气泡
                GameObject game = item.transform.parent.parent.GetComponent<ItemPanel>().game_sctive;
                
                if (game != null)
                {
                    game.transform.SetParent(UIControler.Instance.HiddenDevices());
                }
            }
        }
    }

    public void OnToggleClick_video(Toggle toggle, bool isOn)
    {
        if (isOn)
        {
            foreach (var item in toggle.transform.parent.parent.GetComponentsInChildren<Toggle>(true))
            {
                item.isOn = true;
                //显示气泡
                GameObject game = item.transform.parent.parent.GetComponent<ItemPanel>().game_sctive;
                if (game != null)
                {
                    game.transform.SetParent(UIControler.Instance.DisplaysDevices());
                }
            }
        }
        else
        {
            foreach (var item in toggle.transform.parent.parent.GetComponentsInChildren<Toggle>(true))
            {
                item.isOn = false;
                //关闭气泡
                GameObject game = item.transform.parent.parent.GetComponent<ItemPanel>().game_sctive;
                if (game != null)
                {
                    game.transform.SetParent(UIControler.Instance.HiddenDevices());
                }
            }
        }
    }

    public void SetToggleGroup(GameObject group)
    {
        toggle.group = group.GetComponent<ToggleGroup>();
    }



    private ItemBeanbase currentItemBean;
    //点击Toggle
    public void OnToggleClick(Toggle toggle, bool isOn)
    {

        if (isOn)
        {
            foreach (var item in toggle.transform.parent.parent.GetComponentsInChildren<Toggle>(true))
            {
                item.isOn = true;
                GameObject game = item.transform.parent.parent.GetComponent<ItemPanel>().game_sctive;
                if (game != null)
                {
                    game.SetActive(true);
                }
            }
        }
        else
        {
            foreach (var item in toggle.transform.parent.parent.GetComponentsInChildren<Toggle>(true))
            {
                item.isOn = false;
                GameObject game = item.transform.parent.parent.GetComponent<ItemPanel>().game_sctive;
                if (game != null)
                {
                    game.SetActive(false);
                }
            }
        }

    }


    //添加子物体到集合
    private void AddChild(ItemPanelBase parentItemPanelBase)
    {
        childList.Add(parentItemPanelBase);
        if (childList.Count >= 1)
        {
            downArrow.GetComponent<Image>().sprite = right;
        }
    }

    /// <summary>
    /// 设置父物体，父物体不为一级菜单
    /// </summary>
    /// <param name="parentItemPanelBase"></param>
    public void SetItemParent(ItemPanelBase parentItemPanelBase)
    {
        this.transform.parent = parentItemPanelBase.transform;
        parentItemPanelBase.AddChild(this);
        this.GetComponent<VerticalLayoutGroup>().padding = new RectOffset((int)parentItemPanelBase.downArrow.GetComponent<RectTransform>().sizeDelta.x, 0, 0, 0);
        if (parentItemPanelBase.isOpen)
        {

            this.GetComponent<ItemPanelBase>().AddParentSize((int)this.gameObject.GetComponent<RectTransform>().sizeDelta.y + 5);
            parentItemPanelBase.downArrow.GetComponent<Image>().sprite = down;
        }
        else
        {
            this.transform.gameObject.SetActive(false);
        }
    }



    /// <summary>
    /// 设置父物体，父物体为一级菜单
    /// </summary>
    /// <param name="tran"></param>
    public void SetBaseParent(Transform tran)
    {
        this.transform.parent = tran;
    }

    /// <summary>
    /// 增加一个子物体后更新Panel大小
    /// </summary>
    /// <param name="change"></param>
    public void UpdateRectTranSize(int change)
    {
        this.gameObject.GetComponent<RectTransform>().sizeDelta = new Vector2(startSize.x, this.gameObject.GetComponent<RectTransform>().sizeDelta.y + change);
    }

    /// <summary>
    /// 增加父物体高度
    /// </summary>
    /// <param name="parentItem"></param>
    /// <param name="change"></param>
    public void AddParentSize(int change)
    {
        if (this.transform.parent.GetComponent<ItemPanelBase>() != null)
        {
            this.transform.parent.GetComponent<ItemPanelBase>().UpdateRectTranSize(change);
            this.transform.parent.GetComponent<ItemPanelBase>().AddParentSize(change);
        }
    }



    /// <summary>
    /// 关闭子物体列表
    /// </summary>
    public void CloseChild()
    {
        if (childList.Count == 0) return;
        foreach (ItemPanelBase child in childList)
        {
            child.GetComponent<VerticalLayoutGroup>().spacing = 0;
            child.gameObject.SetActive(false);
            child.GetComponent<ItemPanelBase>().AddParentSize(-(int)child.gameObject.GetComponent<RectTransform>().sizeDelta.y);

        }
        downArrow.GetComponent<Image>().sprite = right;
    }


    /// <summary>
    /// 打开子物体列表
    /// </summary>
    public void OpenChild()
    {
        if (childList.Count == 0) return;
        foreach (ItemPanelBase child in childList)
        {
            child.GetComponent<VerticalLayoutGroup>().spacing = 5;
            child.gameObject.SetActive(true);
            child.GetComponent<ItemPanelBase>().AddParentSize((int)child.gameObject.GetComponent<RectTransform>().sizeDelta.y);
        }
        downArrow.GetComponent<Image>().sprite = down;
    }




    /// <summary>
    /// 删除子物体
    /// </summary>

    //填充Item数据
    public virtual void InitPanelContent(ItemBeanbase itemBeanbase)
    {




    }

}
