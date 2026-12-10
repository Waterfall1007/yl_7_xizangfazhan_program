using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class Person_lsit : SBList
{
    public Transform HiddenEquipment;
    Dictionary<string, JObject> keys;
    Dictionary<string, GameObject> keyss;
    public float refushtime = 30;
    public override void Awake()
    {
        base.Awake();
    }
  
    void OnEnable() {
        StartCoroutine(RefushList());

    }
    void OnDisable() {
        StopCoroutine(RefushList());
        DestroyClose();
    }

    IEnumerator RefushList() {
        DestroyClose();
        Init("人员列表",true);
        keys = DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_PersonSurveillance];
        keyss = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_PersonSurveillance];
        zanwushuju.SetActive(false);
        foreach (var item in keys)
        {
            string name_person=  item.Value.GetValue("name").ToString();
            string hatId = item.Value.GetValue("hatId").ToString();
            
            GameObject game=  Init(0, name_person);
            ItemPanel item1= game.GetComponent<ItemPanel>();
            item1.Devices = hatId;
            item1.KID = kDeviceIdentifier.SB_PersonSurveillance;
            item1.person_online = item.Value.GetValue("isOnline").ToString() == "1" ?  true :  false;
            item1.game_sctive = keyss[item.Key];
            
            //不在线的人变色
            //并且不能点击

            // game.transform.GetChild(0).GetComponent<Button>().onClick.AddListener(() => AddlistenerBt(hatId));
        }
        yield return new WaitForSeconds(refushtime);
    }

    private void AddlistenerBt(string hatId)
    {
      GameObject game=  DataManager.Instance.DevicesList[kDeviceIdentifier.SB_PersonSurveillance][hatId];
        Bubble bubble= game.GetComponent<Bubble>();
        if (bubble.DataSet.GetValue("status").ToString() == "1")
        {
            GameObject game1 = bubble.Devices;
            Camera.main.GetComponent<FollowTrackingCamera3>().ChangeState(new Vector3(40, 0, 0), game1.transform.position, 20f, CameraState.FocuseTarget);
        }
      
    }
}
