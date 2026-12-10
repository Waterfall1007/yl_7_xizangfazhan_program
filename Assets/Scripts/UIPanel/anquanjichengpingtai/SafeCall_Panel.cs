using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class SafeCall_Panel : PanelBase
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


}
