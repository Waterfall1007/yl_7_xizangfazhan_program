using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TipParentEdit : MonoBehaviour
{
  //  public TongXinLianLuoTip3D[] allTongXinLianLuoTip3Ds;
    public Transform tip2DParent;
    public GameObject tip2DItem;
    public string tipName;

    public string mointerJson;

    public void createTip2D()
    {
      
            createTongXinLianLuoTip2DItems();
       
    }


    public void createTongXinLianLuoTip2DItems()
    {

        TongXinLianLuoTip3D[] allTongXinLianLuoTip3Ds = this.transform.GetComponentsInChildren<TongXinLianLuoTip3D>();

        if(allTongXinLianLuoTip3Ds.Length>0 )
        {
            for(int i = 0; i < allTongXinLianLuoTip3Ds.Length; i++)
            {
                TongXinLianLuoTip3D _tip3D = allTongXinLianLuoTip3Ds[i];
                //_tip3D.transform.GetChild(0).gameObject.SetActive(false);

                GameObject item2D = GameObject.Instantiate(tip2DItem, tip2DParent);
                item2D.SetActive(true);
                TongXinLianLuoTip2D _tip2D = item2D.GetComponent<TongXinLianLuoTip2D>();

                _tip3D.target = _tip3D.transform;
                _tip3D.tip2DObj = item2D;

                _tip2D.tipNameText.text = _tip3D.name;
                _tip2D.tip3DTarget = _tip3D.gameObject;
                item2D.name = _tip3D.name;

            }


        }

    }








}
