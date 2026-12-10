using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class PersonPanelData_right : MonoBehaviour
{
    public Person_baojingleixingtongji person_baojingleixingtongji;
    public Person_baojingjiance person_baojingjiance;
    public Person_DingweikaState person_DingweikaState;
    public Person_Jingxiashishigaikuang person_Jingxiashishigaikuang;
    public float refgyshtime = 5 * 60;
    void Start()
    {
        StartCoroutine(RefushData());
    }
    IEnumerator RefushData()
    {

        while (true)
        {
            person_Jingxiashishigaikuang.GetData();
            person_baojingleixingtongji.GetData();
            person_baojingjiance.GetData();
            person_DingweikaState.GetData();
            yield return new WaitForSeconds(refgyshtime);
        }
    }
    private void OnDestroy()
    {
        StopAllCoroutines();
    }
}
