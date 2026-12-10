using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Env_PanelLeft : MonoBehaviour
{
    public float refgyshtime = 15;
    public Env_shishizhuangtaitongji env_Shishizhuangtaitongji;
    public Env_siteInfos env_SiteInfos;
    void Start()
    {
        StartCoroutine(RefushData());
    }

    IEnumerator RefushData()
    {

        while (true)
        {
            env_Shishizhuangtaitongji.RequestData();
            env_SiteInfos.RequesstData();
            yield return new WaitForSeconds(refgyshtime);
        }
    }
}
