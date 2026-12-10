using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Test : MonoBehaviour
{
    public string gisX;
    public string gisY;
    public string pointWz;
    void Start()
    {
      
    }
    private void Update()
    {
        if (Input .GetKeyDown(KeyCode.Space))
        {
            Debug.LogError(ConvertGPS.PointXYZ_method(gisX, gisY, pointWz));
        }
    }

}
