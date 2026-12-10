using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
using System;

public class BubblePerson : MonoBehaviour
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
                if (int.Parse(_DataSet.GetValue("status").ToString()) == 1)//在线
                {
                    _Online = SB_Online.Online;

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
                }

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
            else if (KID == kDeviceIdentifier.SB_PersonHistory)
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

        }
        get { return _DataSet; }
    }
    public SB_Online _Online
    {
        set
        {
            if (value != online)
            {

                online = value;
                if (online == SB_Online.Online)
                {
                    transform.GetComponent<Image>().color = OnlineColor;
                    transform.GetChild(0).GetComponent<Outline>().effectColor = OnlineColor;
                    onclick_nbt.enabled = true;
                    switch (KID)
                    {
                        //case kDeviceIdentifier.SB_VideoSurveillance:
                        //    transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(0, 0);
                        //    break;
                        //case kDeviceIdentifier.SB_ProductionSurveillance:
                        //    break;
                        //case kDeviceIdentifier.SB_EnvironmentSurveillance:
                        //    transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(1, 0);

                        //    break;
                        //case kDeviceIdentifier.SB_JizhanDX:
                        //    transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(3, 0);
                        //    break;
                        //case kDeviceIdentifier.SB_SlopeSurveillance:
                        //    break;
                        //case kDeviceIdentifier.SB_PerimeterSurveillance:
                        //    break;
                        case kDeviceIdentifier.SB_PersonHistory:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(2, 0);
                            transform.SetParent(PersonHistoryManager.Instance._History.DisplaysUI);
                            break;
                        case kDeviceIdentifier.SB_PersonSurveillance1:
                            break;
                        case kDeviceIdentifier.SB_RainfallSurveillance:
                            break;
                        case kDeviceIdentifier.SB_CrackSurveillance:
                            break;
                        case kDeviceIdentifier.SB_DeviceListDX:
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
                        //case kDeviceIdentifier.SB_VideoSurveillance:
                        //    transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(0, 2);

                        //    break;
                        //case kDeviceIdentifier.SB_ProductionSurveillance:
                        //    break;
                        //case kDeviceIdentifier.SB_EnvironmentSurveillance:
                        //    transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(1, 2);

                        //    break;
                        //case kDeviceIdentifier.SB_SlopeSurveillance:
                        //    break;
                        //case kDeviceIdentifier.SB_PerimeterSurveillance:
                        //    break;
                        case kDeviceIdentifier.SB_PersonHistory:
                            transform.GetComponent<Image>().sprite = UIControler.Instance.Get_Bubble_sprites(2, 2);
                            transform.SetParent(PersonHistoryManager.Instance._History.DisplaysUI);
                            break;
                        case kDeviceIdentifier.SB_PersonSurveillance1:
                            break;
                        case kDeviceIdentifier.SB_RainfallSurveillance:
                            break;
                        case kDeviceIdentifier.SB_CrackSurveillance:
                            break;
                        case kDeviceIdentifier.SB_DeviceListDX:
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
            //    case kDeviceIdentifier.SB_VideoSurveillance:
            //        //生成弹窗
            //        tanchuang = UIControler.Instance.Show(KID);
            //        tanchuang.GetComponent<BaseTanchuang>().dataset = DataSet;
            //        tanchuang.transform.SetParent(transform.GetChild(1));
            //        tanchuang.transform.position = transform.GetChild(1).position;
            //        break;

            //    case kDeviceIdentifier.SB_EnvironmentSurveillance:
            //        //生成弹窗
            //        tanchuang = UIControler.Instance.Show(KID);
            //        // tanchuang = MaskLayer.instance.ShowOnlyAlert(kAlertTypes.UI_EnvironmentSurveillanceData, transform.GetChild(1), HB2);
            //        // tanchuang.transform.position = transform.GetChild(1).position;
            //        break;

                case kDeviceIdentifier.SB_PersonHistory:
                    if (tanchuang==null)
                    {
                        tanchuang = UIControler.Instance.Show_history(KID);
                        tanchuang.GetComponent<BaseTanchuang>().dataset = DataSet;
                        tanchuang.transform.SetParent(transform.GetChild(1));
                        tanchuang.transform.position = transform.GetChild(1).position;
                    }
                    else
                    {
                        return;
                    }
                    
                    break;

            }
        }
    }

    public string DevicesID { get; internal set; }
    public GameObject Devices { get; internal set; }
}
