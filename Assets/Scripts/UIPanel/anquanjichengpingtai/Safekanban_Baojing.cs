using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Safekanban_Baojing : MonoBehaviour
{
    public Safe_baojingtongji safe_Baojingtongji;
    public Safe_baojingshishijiance safe_Baojingshishijiance;
    public Safe_baojingqingkuang safe_Baojingqingkuang;
    public float refgyshtime = 15f;


    public Safe_shebeishuliangtongji safe_Shebeishuliangtongji;
    public Safe_shebeizhuangtai  safe_Shebeizhuangtai;
    void Start()
    {
        StartCoroutine(RefushData());
    }
    IEnumerator RefushData()
    {
        while (true)
        {
            
            safe_Shebeishuliangtongji.RequestData();
            safe_Shebeizhuangtai.RequestData();
            safe_Baojingtongji.RequestData();
            safe_Baojingqingkuang.RequestData();
            safe_Baojingshishijiance.RequestData();
            yield return new WaitForSeconds(refgyshtime);
        }
    }

   

    private void OnDestroy()
    {
        StopAllCoroutines();
    }
}
