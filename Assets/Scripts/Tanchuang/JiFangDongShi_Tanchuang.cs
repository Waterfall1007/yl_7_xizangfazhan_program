using Newtonsoft.Json.Linq;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class JiFangDongShi_Tanchuang : BaseTanchuang
{
    public Text titleText;

    public GameObject itemObj;
    public Transform itemParent;

    public Sprite bianDianSpr,fengJiSpr,kongYaJiSpr;

    public override void Start()
    {
        base.Start();

        titleText.text = dataset.GetValue("ftypeName").ToString();

        JArray monitorList = dataset["monitorList"] as JArray;

        if (monitorList != null)
        {
            for (int i = 0; i < monitorList.Count; i++)
            {
                JObject _item = monitorList[i] as JObject;
                string stationId = _item["stationId"].ToString();

                if (itemParent.Find(stationId) != null)
                {
                    GameObject _itemObj = itemParent.Find(stationId).gameObject;
                    JiFangDongShiItem_Tanchuang _itemScr = _itemObj.GetComponent<JiFangDongShiItem_Tanchuang>();
                    _itemScr.setMyData(_item);
                }
                else
                {
                    GameObject _itemObj = GameObject.Instantiate(itemObj, itemParent);
                    _itemObj.SetActive(true);
                    _itemObj.name = stationId;

                    JiFangDongShiItem_Tanchuang _itemScr = _itemObj.GetComponent<JiFangDongShiItem_Tanchuang>();

                    if (titleText.text == "空压机室")
                    {
                        _itemScr.iconSpr = kongYaJiSpr;
                    }
                    else if (titleText.text == "风机硐室")
                    {
                        _itemScr.iconSpr = fengJiSpr;

                    }
                    else if (titleText.text == "中央变电站")
                    {
                        _itemScr.iconSpr = bianDianSpr;

                    }
                    _itemScr.setMyData(_item);
                }



            }



        }



    }

    public override void onInitData()
    {
        base.onInitData();
        titleText.text = dataset.GetValue("ftypeName").ToString();

        JArray monitorList = dataset["monitorList"] as JArray;

        if (monitorList != null)
        {
            for (int i = 0; i < monitorList.Count; i++)
            {
                JObject _item = monitorList[i] as JObject;
                string stationId = _item["stationId"].ToString();

                if (itemParent.Find(stationId) != null)
                {
                    GameObject _itemObj = itemParent.Find(stationId).gameObject;
                    JiFangDongShiItem_Tanchuang _itemScr = _itemObj.GetComponent<JiFangDongShiItem_Tanchuang>();
                    _itemScr.setMyData(_item);
                }
                else
                {
                    GameObject _itemObj = GameObject.Instantiate(itemObj, itemParent);
                    _itemObj.SetActive(true);
                    _itemObj.name = stationId;

                    JiFangDongShiItem_Tanchuang _itemScr = _itemObj.GetComponent<JiFangDongShiItem_Tanchuang>();

                    if (titleText.text == "空压机室")
                    {
                        _itemScr.iconSpr = kongYaJiSpr;
                    }
                    else if (titleText.text == "风机硐室")
                    {
                        _itemScr.iconSpr = fengJiSpr;

                    }
                    else if (titleText.text == "中央变电站")
                    {
                        _itemScr.iconSpr = bianDianSpr;

                    }
                    _itemScr.setMyData(_item);
                }



            }



        }
        //JArray monitorList = dataset["monitorList"] as JArray;

        //if (monitorList != null)
        //{
        //    for (int i = 0; i < monitorList.Count; i++)
        //    {
        //        JObject _item = monitorList[i] as JObject;

        //        GameObject _itemObj = GameObject.Instantiate(itemObj, itemParent);
        //        _itemObj.SetActive(true);
        //        JiFangDongShiItem_Tanchuang _itemScr = _itemObj.GetComponent<JiFangDongShiItem_Tanchuang>();

        //        if (titleText.text == "空压机室")
        //        {
        //            _itemScr.iconSpr = kongYaJiSpr;
        //        }
        //        else if (titleText.text == "风机硐室")
        //        {
        //            _itemScr.iconSpr = fengJiSpr;

        //        }
        //        else if (titleText.text == "中央变电站")
        //        {
        //            _itemScr.iconSpr = bianDianSpr;

        //        }
        //        _itemScr.setMyData(_item);


        //    }



        //}


    }







}
