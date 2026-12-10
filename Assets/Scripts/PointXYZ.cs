using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class PointXYZ : MonoBehaviour
{
    //光可巡的x为x y为z轴。需要确定cad图的平面直角坐标系和unity模型的坐标系的角度
    public  float X;
    public  float Y;
    public  float Z;
    public static PointXYZ Instance;
    private void Awake()
    {
        Instance = this;
    }
    public Vector3 ChangeRealXY(double cacheGisX_d, double cacheGisY_d)
    {
        double cacheGisX = transform.position.z-(cacheGisX_d - X);
        double cacheGisY = transform.position.x + (cacheGisY_d - Y);
        return new Vector3((float)cacheGisY, 4024f, (float)cacheGisX);
    }
}
