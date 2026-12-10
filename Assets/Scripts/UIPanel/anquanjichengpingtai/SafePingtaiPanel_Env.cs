using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class SafePingtaiPanel_Env : PanelBase
{
    public Button shouqi_bt;
    private bool shouqi_bool = true;
    public override void Start()
    {
        base.Start();

        shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
        shouqi_bt.onClick.AddListener(() =>
        {
            shouqi_bool = !shouqi_bool;
            if (shouqi_bool)
            {
                Show(null);
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
            }
            else
            {
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "打\n开";
                Close(null);

            }
        });
    }

    public void xiaoJingBtnClick()
    {
        string ip = Global.ServerIP + Global.HttpUrlMethod["Env_ClearError"];
        string msg = $"siteId={Global.siteID}";

        NetworkManager.Instance.GeNetGetRequest(ip, msg,  ENV_BaojingCallback);
    }

    public void fuWeiBtnClick()
    {
        string ip = Global.ServerIP + Global.HttpUrlMethod["Env_ResetError"];
        string msg = $"siteId={Global.siteID}";

        NetworkManager.Instance.GeNetGetRequest(ip, msg,  ENV_BaojingCallback);
    }
    private void ENV_BaojingCallback(string obj)
    {
       
    }
}
