using Newtonsoft.Json.Linq;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using System;

public class ItemPanel : ItemPanelBase,IPointerEnterHandler,IPointerExitHandler
{
  
    public string Name { get; set; }
    public string Car;
    public GameObject shangqiang_bt;
    public GameObject person_bt;
    //对应的设备ID
    public string Devices;
    public object NEED_OBJ;
    public override void InitPanelContent(ItemBeanbase itemBeanbase)
    {
        base.InitPanelContent(itemBeanbase);
        ItemBean itemBean = (ItemBean)itemBeanbase;
        //this.transform.Find("ContentPanel/Text").GetComponent<Text>().text = itemBean.name + itemBean.age;
        this.transform.Find("ContentPanel/Text").GetComponent<Text>().text = itemBean.name;
        Name = itemBean.name;
    }

    private void Start()
    {
        transform.GetChild(0).GetComponent<Button>().onClick.AddListener(delegate ()
          {

              OnClick();

          });

        if (KID==kDeviceIdentifier.SB_VideoSurveillance)
        {
            OnToggleClick_video(toggle,true); 
            if (shangqiang_bt != null&&!isTitle)
            {
                shangqiang_bt.GetComponent<Button>().onClick.AddListener(() =>
                {
                    ShangqiangMethod();

                });
            }
        }
        else if (KID == kDeviceIdentifier.SB_PersonSurveillance)
        {
            if (person_online)
            {
                toggle.gameObject.SetActive(true);
                OnToggleClick_Person(toggle, true);
            }
            else
            {
                toggle.gameObject.SetActive(false);
                // OnToggleClick_Person(toggle, false);
            }
            if (person_bt != null)
            {
                person_bt.GetComponent<Button>().onClick.AddListener(() =>
                {
                    Person_historyMethod();

                });
            }
        }
        else if (KID==kDeviceIdentifier.SB_EnvironmentSurveillance)
        {
            OnToggleClick_video(toggle, true);
        }
        else if (KID == kDeviceIdentifier.SB_Model_NoPosition)
        {
            OnToggleClick(toggle, true);
        }
        else
        {
            OnToggleClick(toggle, true);
        }
       
    }


    /// <summary>
    /// 是有效的双击标记
    /// </summary>
    private bool isEffectiveDoubleClick = false;


    public void OnClick()
    {
        //处理双击
        if (isEffectiveDoubleClick == false)
        {
            isEffectiveDoubleClick = true;
            Invoke("SwitchEffectDoubleClick", 0.3f);//0.3秒后  视为无效的双击
        }
        else//成功双击
        {
            
            switch (KID)
            {
                case kDeviceIdentifier.SB_VideoSurveillance:
                    NameWay(DataManager.Instance.DevicesList[KID][Devices].GetComponent<Bubble>().Devices,50,15);
                  
                    break;
               
                case kDeviceIdentifier.SB_EnvironmentSurveillance:
                    NameWay(DataManager.Instance.DevicesList[KID][Devices].GetComponent<Bubble>().Devices, 50, 15);
                    break;
                case kDeviceIdentifier.SB_PersonSurveillance:
                    //
                  
                    //Hashtable HB5 = new Hashtable();
                    Bubble bubble = DataManager.Instance.DevicesList[KID][Devices].GetComponent<Bubble>();
                   // HB5["JObj"] = bubble.DataSet;
                    // GameObject GObj5 = MaskLayer.instance.ShowOnlyAlert(kAlertTypes.UI_Person, GameManager.instance.DevicesList[KID][Devices].GetComponent<Bubble>().transform.GetChild(1), HB5);
                    // GObj5.transform.position = GameManager.instance.DevicesList[KID][Devices].GetComponent<Bubble>().transform.GetChild(1).position;
                    
                    if (bubble.DataSet.GetValue("isOnline").ToString()=="1")
                    {
                        NameWay(bubble.Devices, 5, 3);
                        bubble.transform.SetAsLastSibling();
                    }
                    break;
                case kDeviceIdentifier.SB_JizhanDX:
                    Bubble jizhanbubble = DataManager.Instance.DevicesList[KID][Devices].GetComponent<Bubble>(); 
                    NameWay(jizhanbubble.Devices, 5, 0);
                    break;
                case kDeviceIdentifier.special:
                    break;
                case kDeviceIdentifier.SB_Model_NoPosition:
                    CameraFocus focus = game_sctive.GetComponent<CameraFocus>();
                    if (game_sctive!=null&& focus != null) focus.FocusTarget();
                    break;
                default:
                    break;
            }
        

            isEffectiveDoubleClick = false;
            
        }
    }
    private void SwitchEffectDoubleClick()
    {
        isEffectiveDoubleClick = false;
    }

    public void NameWay(GameObject Obj,int distance, float height)
    {
        Camera.main.gameObject.GetComponent<FollowTrackingCamera3>().HandleRefocus(Obj, distance, height);
        // GameManager.instance.mainCamera.gameObject.GetComponent<FollowTrackingCamera3>().HandleRefocus(Obj, distance, height);

    }

    public virtual void OnPointerEnter(PointerEventData eventData)
    {
       if (kDeviceIdentifier.SB_VideoSurveillance== KID)
       {
            if (!isTitle)
            {
                shangqiang_bt.SetActive(true);
            }

        }
        else if (kDeviceIdentifier.SB_PersonSurveillance== KID)
        {
            if (!isTitle)
            {
                person_bt.SetActive(true);
            }
            
        }
        
    }
    private void Person_historyMethod() {

        Debug.LogError("Person_historyMethod");
        Bubble bubble = DataManager.Instance.DevicesList[KID][Devices].GetComponent<Bubble>();
        PersonHistoryManager.Instance.OpenHistory(bubble.DataSet);
    }
    private void ShangqiangMethod()
    {
        Bubble bubble = DataManager.Instance.DevicesList[KID][Devices].GetComponent<Bubble>();
        //
        shipin_shangqiang shipin=  (shipin_shangqiang)NEED_OBJ;
        shipin.UPVideo_Action.Invoke(bubble.DataSet.GetValue("id").ToString());
    }

    public virtual void OnPointerExit(PointerEventData eventData)
    {
        if (kDeviceIdentifier.SB_VideoSurveillance == KID)
        {
            shangqiang_bt.SetActive(false);
        }
        else if (kDeviceIdentifier.SB_PersonSurveillance == KID)
        {
            person_bt.SetActive(false);
        }
    }
}
