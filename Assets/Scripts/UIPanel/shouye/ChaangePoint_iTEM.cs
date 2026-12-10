using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
public class ChaangePoint_iTEM : PointerBase
{
    public Button bt;
    public Text name_;

   
    void Start()
    {
        image.enabled = false;

        bt.onClick.AddListener(()=> {
            //µ¼º½
            CxCamera.instance.flyPoint(name_.text);
        });


    }

}
