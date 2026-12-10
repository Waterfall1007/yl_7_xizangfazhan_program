using Newtonsoft.Json.Linq;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TongxunList : SBList
{
    public Transform HiddenEquipment; 
    Dictionary<string, GameObject> keys;
    public float refushtime = 5 * 60;
    public override void Awake()
    {
        base.Awake();
    }
  
    void OnEnable()
    {
        StartCoroutine(RefushList());

    }
    void OnDisable()
    {
        StopCoroutine(RefushList());
        DestroyClose();
    }
    IEnumerator RefushList()
    { 

        DestroyClose();
        Init("基站列表");
        keys = DataManager.Instance.DevicesList[kDeviceIdentifier.SB_JizhanDX];
        zanwushuju.SetActive(false);
        foreach (var item in keys)
        {
            GameObject game = Init(0, item.Key.ToString());
            ItemPanel item1 = game.GetComponent<ItemPanel>();
            item1.KID = kDeviceIdentifier.SB_JizhanDX;
            item1.game_sctive = item.Value;//气泡
            item1.Devices = item.Key;
            //不在线的人变色
            //并且不能点击

            // game.transform.GetChild(0).GetComponent<Button>().onClick.AddListener(() => AddlistenerBt(hatId));
        }
        yield return null;
    }
}
