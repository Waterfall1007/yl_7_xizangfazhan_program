using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Env_PanelRight : MonoBehaviour
{
    public Env_Historybaojingcount _Historybaojingcount;
    public Env_baojingleixingtongji env_Baojingleixingtongji;
    public Env_baojingjiance env_Baojingjiance;
    public float refgyshtime=15;
    void Start()
    {
        StartCoroutine(RefushData());
    }

    IEnumerator RefushData()
    {

        while (true)
        {
            _Historybaojingcount.RequestData();
            env_Baojingleixingtongji.RequestData();
            env_Baojingjiance.RequestData();
            yield return new WaitForSeconds(refgyshtime);
        }
    }
}
