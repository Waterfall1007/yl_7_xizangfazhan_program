using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TipsManager : UnitySinglon<TipsManager>
{
    public GameObject prefab_action;
    public GameObject prefab_nomal;
    public Transform preab_trans;
    public override void Awake()
    {
        base.Awake();
    }


    public void ShowTips(string msg,TipType tipType, System.Action action = null) {
        switch (tipType)
        {
            case TipType.Nomal:
                GameObject tip = Instantiate(prefab_nomal, preab_trans);
                tip.GetComponent<Tips>().ShowTip(msg, action);
                break;
            case TipType.Action:
                GameObject tipaction = Instantiate(prefab_action, preab_trans);
                tipaction.GetComponent<Tips>().ShowTip(msg, action);
                break;
            default:
                break;
        }
       

    }
}
public enum TipType { 

Nomal,
Action
}
