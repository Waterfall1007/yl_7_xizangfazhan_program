using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class SB_YRDWList : SBList
{


    public Transform HiddenEquipment;
    public override void Awake()
    {
        base.Awake();


        itemPanelList = new List<GameObject>();




        Init("井下列表");
        Init("井上列表");
        Init("井4546列表");

        Init(0,"2555巷道");
        Init(0, "2666巷道");
        Init(1,"2150巷道");
        Init(2, "2454巷道");

    }


   









}
