using Newtonsoft.Json.Linq;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class JiFangDongShiItem_Tanchuang : MonoBehaviour
{

    public Text titleText,timerText;

    public Image iconImg;
    public Sprite iconSpr;

    public GameObject valueTextObj;
    public Transform valueTextParent;

    


    public void setMyData(JObject _jobj)
    {
        iconImg.sprite = iconSpr;
        titleText.text = _jobj["stationName"].ToString();

        JArray _extList = _jobj["extList"] as JArray;

        if( _extList != null)
        {
            for(int i=0; i<_extList.Count; i++)
            {
                JObject _eio = _extList[i]as JObject;
                string _name = _eio["showName"].ToString();
                string _monitorTime = _eio["monitorTime"].ToString();
                timerText.text = _monitorTime;

                if (valueTextParent.Find(_name) != null)
                {
                    GameObject _vtObj = valueTextParent.Find(_name).gameObject;
                    _vtObj.SetActive(true);
                    _vtObj.transform.GetChild(0).GetComponent<Text>().text = _eio["monitorData"].ToString();
                }else
                {
                    GameObject _vtObj = GameObject.Instantiate(valueTextObj, valueTextParent);
                    _vtObj.SetActive(true);

                    _vtObj.name = _name;

                    _vtObj.GetComponent<Text>().text = _name + "(" + _eio["unit"].ToString() + ")";
                    _vtObj.transform.GetChild(0).GetComponent<Text>().text = _eio["monitorData"].ToString();
                }
               
            }
        }


    }






}
