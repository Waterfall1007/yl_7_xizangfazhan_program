using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Env_PanelList : SBList
{
    public float refushtime = 30;
    public override void Awake()
    {
        base.Awake();
    }
    Dictionary<string, GameObject> env_list = null;
    Dictionary<string, JObject> env_list_data=null;
    IEnumerator RefushList()
    {
        zanwushuju.SetActive(false);
        Init("环境列表");
        env_list= DataManager.Instance.DevicesList[kDeviceIdentifier.SB_EnvironmentSurveillance];
        env_list_data = DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_EnvironmentSurveillance];
        foreach (var item in env_list_data)
        {
            string stationName = item.Value.GetValue("middlePiece").ToString() +"-"+ item.Value.GetValue("stationName").ToString();
            string stationId = item.Value.GetValue("stationId").ToString();

            GameObject game = Init(0, stationName);
            ItemPanel item1 = game.GetComponent<ItemPanel>();
            item1.Devices = stationId;
            item1.KID = kDeviceIdentifier.SB_EnvironmentSurveillance ;

            item1.game_sctive = env_list[item.Key];
        }

        yield return new WaitForSeconds(refushtime);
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
}
