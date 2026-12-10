using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class PersonPanelData_left : MonoBehaviour
{
    public Person_jingxiarenyuantongji person_Jingxiarenyuantongji;
    public Person_jiankajilu person_jiankajilu;
    public float refgyshtime = 5 * 60;
    void Start()
    {
        StartCoroutine(RefushData());
    }
    IEnumerator RefushData() {

        while (true)
        {
            person_Jingxiarenyuantongji.GetData();
            person_jiankajilu.GetData();
            yield return new WaitForSeconds(refgyshtime);
        }
    }
 
}
