using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
using System;

public class Bubble : MonoBehaviour
{
    public kDeviceIdentifier KID;
    public SB_Online online = SB_Online.special;

    public Color OnlineColor = new Color32(255, 255, 255, 255);
    public Color OffLineColor = new Color32(160, 160, 160, 255);
    public Color PoliceSColor = new Color32(250, 99, 90, 255);

    private JObject _DataSet;

    public JObject DataSet
    {

        set
        {
            _DataSet = value;
            if (KID == kDeviceIdentifier.SB_EnvironmentSurveillance)
            {
                _Online = SB_Online.Online;
                if (int.Parse(_DataSet.GetValue("isAlarm").ToString()) == 1)//报警
                {
                    State = SB_State.Police;
                }
                else
                {
                    State = SB_State.Mormal;
                }
                /*
                if (int.Parse(_DataSet.GetValue("status").ToString()) == 1)//在线
                {
                    

                    //if (int.Parse(_DataSet.GetValue("isAble").ToString()) == 1)//报警
                    //{
                    //    State = SB_State.Police;
                    //}
                    //else
                    //{
                    //    State = SB_State.Mormal;
                    //}

                }
                else
                {
                    _Online = SB_Online.OffLine;
                }*/

            }
            else if (KID == kDeviceIdentifier.SB_VideoSurveillance)
            {
                _Online = SB_Online.Online;
                // if (int.Parse(_DataSet.GetValue("status").ToString()) == 1)//在线
                // {
                //     _Online = SB_Online.Online;
                //
                //     //if (int.Parse(_DataSet.GetValue("isAble").ToString()) == 1)//报警
                //     //{
                //     //    State = SB_State.Police;
                //     //}
                //     //else
                //     //{
                //     //    State = SB_State.Mormal;
                //     //}
                //
                // }
                // else
                // {
                //     _Online = SB_Online.OffLine;
                // }

            }
            else if (KID == kDeviceIdentifier.SB_PersonSurveillance)
            {
                if (int.Parse(_DataSet.GetValue("isOnline").ToString()) == 1)
                {
                    _Online = SB_Online.Online;
                }
                else
                {
                    _Online = SB_Online.OffLine;
                }
            }
            else if (KID == kDeviceIdentifier.SB_JizhanDX)
            {
                _Online = SB_Online.Online;
            }
            else if (KID == kDeviceIdentifier.SB_JiFangDongShi)
            {
                if (tanchuang != null)
                {
                    BaseTanchuang baseTanchuang = tanchuang.GetComponent<BaseTanchuang>();
                    baseTanchuang.dataset = DataSet;
                    baseTanchuang.onInitData();
                }
              
            }else if (KID == kDeviceIdentifier.SB_WaterMointer)
            {
                if (tanchuang != null)
                {
                    BaseTanchuang baseTanchuang = tanchuang.GetComponent<BaseTanchuang>();
                    baseTanchuang.dataset = DataSet;
                    baseTanchuang.onInitData();
                }
            }

        }
        get { return _DataSet; }
    }
    public SB_Online _Online
    {
        set
        {
            //只有状态改版才判断在不在线，只是针对人员车辆这种，因为人员车辆等需要移动
            
            if (KID==kDeviceIdentifier.SB_PersonSurveillance)
            {
                if (value != online) {
                    online = value;
                    if (online == SB_Online.Online)
                    {
                        transform.GetComponent<Image>().color = OnlineColor;
                        transform.GetChild(0).GetComponent<Outline>().effectColor = OnlineColor;
                        onclick_nbt.enabled = true;

                        Person_Move person_Move= Devices.GetComponent<Person_Move>();
                        person_Move.EndRequestMove();
                        transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(2, 0);
                        if (UIControler.Instance.panel_Type==Panel_Type.人员||UIControler.Instance.panel_Type==Panel_Type.安全看板)
                        {
                            transform.SetParent(UIControler.Instance.DisplaysDevices());
                            Devices.transform.SetParent(ModelManager.Instance.DisplaysDevices);

                            person_Move.zu001?.SetActive(true);
                            person_Move.StartRequestMove();
                        }
                        else
                        {
                            transform.SetParent(UIControler.Instance.HiddenDevices());
                            Devices.transform.SetParent(ModelManager.Instance.HideDevices);
                            person_Move.zu001?.SetActive(false);
                            person_Move.EndRequestMove();
                        }
                       
                    }
                    else
                    {
                        transform.GetComponent<Image>().color = OffLineColor;
                        transform.GetChild(0).GetComponent<Outline>().effectColor = OffLineColor;
                        onclick_nbt.enabled = false;

                        transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(2, 2);
                        Devices.transform.SetParent(ModelManager.Instance.HideDevices);
                        transform.SetParent(UIControler.Instance.HiddenDevices());
                        Devices.GetComponent<Person_Move>().EndRequestMove();
                    }

                }
            }
            else
            {
                transform.GetComponent<Image>().color = OnlineColor;
                transform.GetChild(0).GetComponent<Outline>().effectColor = OnlineColor;
                onclick_nbt.enabled = true;
                online = value;
                if (online == SB_Online.Online)
                {
                    switch (KID)
                    {
                        case kDeviceIdentifier.SB_VideoSurveillance:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(0, 0);
                            break;
                        case kDeviceIdentifier.SB_EnvironmentSurveillance:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(1, 0);
                            break;
                        case kDeviceIdentifier.SB_SlopeSurveillance:
                            break;
                        case kDeviceIdentifier.SB_PersonHistory:
                            break;
                        case kDeviceIdentifier.SB_JizhanDX:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(3, 0);
                            break;
                        case kDeviceIdentifier.special:
                            break;
                    }
                }
                else
                {
                    transform.GetComponent<Image>().color = OffLineColor;
                    transform.GetChild(0).GetComponent<Outline>().effectColor = OffLineColor;
                    onclick_nbt.enabled = false;
                    switch (KID)
                    {
                        case kDeviceIdentifier.SB_VideoSurveillance:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(0, 2);
                            break;
                        case kDeviceIdentifier.SB_EnvironmentSurveillance:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(1, 2);
                            break;
                        case kDeviceIdentifier.SB_JizhanDX:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(3, 2);
                            break;
                        case kDeviceIdentifier.special:
                            break;
                    }
                }
            }
           
        }
        get { return _Online; }
    }

    internal void ItemWay(JObject value)
    {

    }

    //正常异常
    private SB_State _State = SB_State.special;
    public SB_State State
    {
        set
        {
            if (value != _State)
            {
                _State = value;

                if (_State == SB_State.Police)//报警
                {
                    transform.GetComponent<Image>().color = new Color(1, 0, 0, 1);
                }
                else
                {
                    transform.GetComponent<Image>().color = new Color(1, 1, 1, 1);
                }
            }
        }
        get
        {
            return _State;
        }

    }
    public Button onclick_nbt;
    private void Start()
    {
        onclick_nbt.onClick.AddListener(() =>
        {
            this.transform.SetAsLastSibling();
            OnClick();
        });
    }
    GameObject tanchuang = null;
    private void OnClick()
    {
        if (tanchuang != null) return;
        //没有弹窗说明
        if (transform.GetChild(1).childCount < 1)
        {
           
            switch (KID)
            {
                case kDeviceIdentifier.SB_VideoSurveillance:
                    //生成弹窗
                    tanchuang = UIControler.Instance.Show(KID);
                  
                    tanchuang.transform.SetParent(transform.GetChild(1));
                    tanchuang.transform.position = transform.GetChild(1).position;
                    break;

                case kDeviceIdentifier.SB_EnvironmentSurveillance:
                    //生成弹窗
                    tanchuang = UIControler.Instance.Show(KID);
                    tanchuang.transform.SetParent(transform.GetChild(1));
                    tanchuang.transform.position = transform.GetChild(1).position;
                    break;

                case kDeviceIdentifier.SB_PersonSurveillance:
                    tanchuang = UIControler.Instance.Show(KID);
                    tanchuang.transform.SetParent(transform.GetChild(1));
                    tanchuang.transform.position = transform.GetChild(1).position;
                    break;
                case kDeviceIdentifier.SB_WaterMointer:
                    tanchuang = UIControler.Instance.Show(KID);
                    tanchuang.transform.SetParent(transform.GetChild(1));
                    tanchuang.transform.position = transform.GetChild(1).position;

                    break;
                case kDeviceIdentifier.SB_JiFangDongShi:
                    tanchuang = UIControler.Instance.Show(KID);
                    tanchuang.transform.SetParent(transform.GetChild(1));
                    tanchuang.transform.position = transform.GetChild(1).position;

                    break;
            }
            BaseTanchuang baseTanchuang = tanchuang.GetComponent<BaseTanchuang>();
            baseTanchuang.dataset = DataSet;
            baseTanchuang.parent = transform.GetChild(1);
        }
    }

    public string DevicesID { get; internal set; }
    public GameObject Devices { get; internal set; }
}
