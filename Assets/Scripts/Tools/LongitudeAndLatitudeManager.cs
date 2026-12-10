using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using System;

using Object = UnityEngine.Object;

public class LongitudeAndLatitudeManager : MonoBehaviour
{

    private static LongitudeAndLatitudeManager instance;
    public static LongitudeAndLatitudeManager Instance
    {
        get
        {
            return instance;
        }
    }

    //地球半径
    static double EARTH_RADIUS = 6378.137;//km 地球半径 平均值，千米

    //经纬度测量原点
    [Header("经纬度测量原点")]
    public LongitudeAnd OriginPoint;

    //经纬度测量对应点
    [Header("经纬度测量对应点")]
    public LongitudeAnd CalculatePoint;

    //经度比例
    [HideInInspector]
    private double fLongitudeRate;

    //纬度比例
    [HideInInspector]
    private double fLatitudeRate;

    //高度比例
    [HideInInspector]
    private double fHeightRate;

    //长度比例
    [HideInInspector]
    private double fDisRate;


    void Awake()
    {
        //      -- 1 单例
        if (instance == null)
        {
            instance = this;
        }

        //      -- 2 计算比例
        CalculateRate();
    }

    /// <summary>
    /// 计算某经纬度坐标在世界坐标中的位置
    ///
    /// 地球经纬度   -->   unity世界坐标   默认返回高度  1024
    /// </summary>
    /// <param 纬度="lat"></param>
    /// <param 经度="lng"></param>
    public Vector3 GetWorldPos(double lat, double lng)
    {
        double TargetZ = fLongitudeRate * (lat - OriginPoint.Latitude) + (double)OriginPoint.gameObject.transform.position.z;
        double TargetX = fLatitudeRate * (lng - OriginPoint.Longitude) + (double)OriginPoint.gameObject.transform.position.x;

        return new Vector3((float)TargetX, 1024f, (float)TargetZ);
    }

    /// <summary>
    /// 纠偏获取位置
    /// </summary>
    /// <param name="lat"></param>
    /// <param name="lng"></param>
    /// <returns></returns>
    public Vector3 GetWorldPosCorrect(double lat, double lng)
    {
        double TargetZ = fLongitudeRate * (lat - OriginPoint.Latitude) + (double)OriginPoint.gameObject.transform.position.z;
        double TargetX = fLatitudeRate * (lng - OriginPoint.Longitude) + (double)OriginPoint.gameObject.transform.position.x;

        // 历史轨迹纠偏
        TargetX += 4.7f;
        TargetZ += +5.4f;

        //        Debug.LogError($"{TargetX}  <---->  {TargetZ}");

        return new Vector3((float)TargetX, 1024f, (float)TargetZ);
    }

    /// <summary>
    /// 计算世界坐标在经纬度坐标中的位置
    ///
    ///  unity世界坐标   -->   地球经纬度
    /// </summary>
    /// <param 纬度="lat"></param>
    /// <param 经度="lng"></param>
    public void GetLngLatPos(Vector3 v3pos, out double lng, out double lat)
    {
        lng = (v3pos.x - (double)OriginPoint.gameObject.transform.position.x) / fLatitudeRate + OriginPoint.Longitude;
        lat = (v3pos.z - (double)OriginPoint.gameObject.transform.position.z) / fLongitudeRate + OriginPoint.Latitude;
    }






    /// <summary>
    /// 计算世界坐标中长度在经纬度坐标中的对应值
    ///
    /// unity世界长度  -->   地球经纬度长度
    /// </summary>
    /// <param 纬度="lat"></param>
    /// <param 经度="lng"></param>
    public float GetLngLatDis(float fDis)
    {
        float lnglatDis = 0;

        lnglatDis = fDis / (float)fDisRate;

        return lnglatDis;
    }

    /// <summary>
    /// 计算经纬度比例尺
    /// </summary>
    private void CalculateRate()
    {
        //    1 经度比例
        fLongitudeRate = ((double)CalculatePoint.gameObject.transform.position.z - (double)OriginPoint.gameObject.transform.position.z) / ((double)CalculatePoint.Latitude - (double)OriginPoint.Latitude);
        //   2 维度比例
        fLatitudeRate = ((double)CalculatePoint.gameObject.transform.position.x - (double)OriginPoint.gameObject.transform.position.x) / ((double)CalculatePoint.Longitude - (double)OriginPoint.Longitude);
        //    3 高度比例
        fHeightRate = (CalculatePoint.Height - OriginPoint.Height) / (CalculatePoint.gameObject.transform.position.y - OriginPoint.gameObject.transform.position.y);

        //    4 距离比例
        fDisRate = (double)Vector3.Distance(CalculatePoint.gameObject.transform.position, OriginPoint.gameObject.transform.position) / (double)GetDistance((double)CalculatePoint.Latitude, (double)CalculatePoint.Longitude, (double)OriginPoint.Latitude, (double)OriginPoint.Longitude);
    }

    /// <summary>
    /// 计算两点位置的距离，返回两点的距离，单位 米
    /// 该公式为GOOGLE提供，误差小于0.2米
    /// </summary>
    /// <param name="lat1">第一点纬度</param>
    /// <param name="lng1">第一点经度</param>
    /// <param name="lat2">第二点纬度</param>
    /// <param name="lng2">第二点经度</param>
    /// <returns></returns>
    private double GetDistance(double lat1, double lng1, double lat2, double lng2)
    {
        double radLat1 = rad(lat1);
        double radLat2 = rad(lat2);
        double a = radLat1 - radLat2;
        double b = rad(lng1) - rad(lng2);
        double s = 2 * Math.Asin(Math.Sqrt(Math.Pow(Math.Sin(a / 2), 2)
                + Math.Cos(radLat1) * Math.Cos(radLat2)
                * Math.Pow(Math.Sin(b / 2), 2)));
        s = s * EARTH_RADIUS;
        s = Math.Round(s * 10000d) / 10000d;
        s = s * 1000;
        return s;
    }



    private static double rad(double d)
    {
        return d * Math.PI / 180.0;
    }
}
