using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.Serialization;
using UnityEngine.UI;

public class ButtonManager : MonoBehaviour
{


    public bool useParentTranform = false;

    public RectTransform parentRectTransform;




    [Header("是否默认排斥其他按钮")]
    public bool isDefaultExcludeOtherButtons = true;



    private Button thisButton;

    [Header("取消选择此按钮事件")]
    public UnityEvent OnDeselectEvent;



    [Header("选择此按钮事件")]
    public UnityEvent OnSelectEvent;






    [Header("按钮默认状态的图片 ")]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    public Sprite onDeselectUI;



    [Header("按钮按下的状态的图片 ")]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    public Sprite onSelectUI;


    [Header("图标（可选）")]
    public Image iconImage;
    public Sprite iconOnSelect;
    public Sprite iconOnDeselect;

    private void ApplyIcon(Sprite s)
    {
        if (iconImage != null && s != null) iconImage.sprite = s;
    }

    /// <summary>
    /// 记录按钮状态
    /// </summary>
    public bool isSelectedState = false;


    private void Awake()
    {
        thisButton = GetComponent<Button>();
        EventTriggerListener.Get(thisButton.gameObject).onClick = OnClick;
        //EventTriggerListener.Get(thisButton.gameObject).onDeselect = OnDeselect;        因为点击其他非按钮的UI界面也会触发   所有不符合需求
    }



    /// <summary>
    /// 监听按钮的点击事件
    /// </summary>
    public void SetClickEvent()
    {
        EventTriggerListener.Get(thisButton.gameObject).onClick = OnClick;
    }


    /// <summary>
    /// 取消监听按钮的点击事件
    /// </summary>
    public void CancelClickEvent()
    {
        EventTriggerListener.Get(thisButton.gameObject).onClick = null;
    }







    /// <summary>
    /// 当按钮点击时
    /// </summary>
    /// <param name="go"></param>
    public void OnClick(GameObject go)
    {
        if (isSelectedState == false /*&& MiningTransportManager.boo*/) //如果按钮不是选中状态
        {

            //切换图片为选中状态的图片
            this.transform.GetComponent<Image>().sprite = onSelectUI;
            ApplyIcon(iconOnSelect);
            //thisButton.spriteState = b2;//设置为按下状态
            functionClick();
            isSelectedState = true;

            this.transform.GetComponent<Image>().raycastTarget = false;

            // 2 如果默认排斥其他按钮
            if (isDefaultExcludeOtherButtons)
            {



                //如果其他按钮处于触发状态  调用它关闭其他按钮
                ButtonManager[] buttonManagers = this.transform.parent.GetComponentsInChildren<ButtonManager>();//获取兄弟的buttonManager组件

                //发送兄弟的按钮的取消状态
                foreach (ButtonManager controller in buttonManagers)
                {
                    if (controller.gameObject.name.Equals(this.gameObject.name) == false) //如果不自己  说明是自己的兄弟按钮
                    {
                        if (controller.isSelectedState == true)
                        {
                            controller.OnDeselect(controller.gameObject);

                        }


                    }
                }







            }


            if (OnSelectEvent != null)
            {
                OnSelectEvent.Invoke();
            }

        }
       // else if (isSelectedState == true /*&& MiningTransportManager.boo*/)//如果按钮是选中状态
       // {
       //
       //
       //     OnDeselect(this.gameObject);//取消选中
       //                                 // thisButton.spriteState = b1;//改变按钮颜色
       //
       //
       //
       //
       // }
        //else if(MiningTransportManager.boo)
        //{
        //    Aries_Tips._instance.ShowTips("暂 未 开 放");
        //}
    }

    /// <summary>
    /// 取消选择
    /// </summary>
    /// <param name="go"></param>
    public void OnDeselect(GameObject go)
    {

        isSelectedState = false;
        this.transform.GetComponent<Image>().sprite = onDeselectUI;
        ApplyIcon(iconOnDeselect);
        go.transform.GetComponent<Image>().raycastTarget = true;
        if (OnDeselectEvent != null)
        {
            OnDeselectEvent.Invoke();
        }

    }



    private void functionClick()
    {
       
    }


}
