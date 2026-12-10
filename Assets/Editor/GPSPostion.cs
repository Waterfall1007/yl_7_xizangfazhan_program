using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using System;

public class GPSPostion : EditorWindow
{
    public GameObject fab;
    public GameObject OriginPoint_obj;
    public GameObject CalculatePoint_obj;
    string lat;
     string lng;
    private void OnEnable()
    {

    }
    [MenuItem("Test/gpsPosition")]
    public static void TEstPosition() { 
        GPSPostion gPS=(GPSPostion)EditorWindow.GetWindow(typeof(GPSPostion),false, "gpsPosition",true);
        gPS.Show();
    }

    private void OnGUI()
    {
        lat = GUI.TextField(new Rect(0, 100, 100, 100), lat);
        lng = GUI.TextField(new Rect(100, 100, 100, 100), lng);
        fab = EditorGUILayout.ObjectField(new GUIContent("实例的物体:",""), fab, typeof(GameObject),true)as GameObject;
        OriginPoint_obj = EditorGUILayout.ObjectField(new GUIContent("源1物体", ""), OriginPoint_obj, typeof(GameObject), true) as GameObject;
        CalculatePoint_obj = EditorGUILayout.ObjectField(new GUIContent("源2物体", ""), CalculatePoint_obj, typeof(GameObject), true) as GameObject;
        if (GUILayout.Button("查看坐标"))
        {
            //生成模型
            double lat_d=  double.Parse(lat);
            double lng_d = double.Parse(lng);
       
            Vector3 worldPos =
                    LongitudeAndLatitudeManager_test.GetWorldPos(OriginPoint_obj, CalculatePoint_obj, lat_d, lng_d);
            Vector3 vector3 = GPSTool.SetHeight(worldPos);
            GameObject instantiate2 = GameObject.Instantiate(fab, vector3, new Quaternion(),
                 fab.transform.parent);
            instantiate2.SetActive(true);
        }
    }
}
public class LongitudeAndLatitudeManager_test {

    //经度比例
    [HideInInspector]
    private static double fLongitudeRate;

    //纬度比例
    [HideInInspector]
    private static double fLatitudeRate;

    //高度比例
    [HideInInspector]
    private static double fHeightRate;

    //长度比例
    [HideInInspector]
    private static double fDisRate;
    public static Vector3 GetWorldPos(GameObject OriginPoint_obj, GameObject CalculatePoint_obj, double lat, double lng)
    {

        LongitudeAnd OriginPoint = OriginPoint_obj.GetComponent<LongitudeAnd>();
        LongitudeAnd CalculatePoint = CalculatePoint_obj.GetComponent<LongitudeAnd>();
        //    1 经度比例
        fLongitudeRate = ((double)CalculatePoint.gameObject.transform.position.z - (double)OriginPoint.gameObject.transform.position.z) / (CalculatePoint.Latitude - OriginPoint.Latitude);
        //   2 维度比例
        fLatitudeRate = ((double)CalculatePoint.gameObject.transform.position.x - (double)OriginPoint.gameObject.transform.position.x) / (CalculatePoint.Longitude - OriginPoint.Longitude);
        //    3 高度比例
        fHeightRate = (CalculatePoint.Height - OriginPoint.Height) / (CalculatePoint.gameObject.transform.position.y - OriginPoint.gameObject.transform.position.y);

        //    4 距离比例
        fDisRate = Vector3.Distance(CalculatePoint.gameObject.transform.position, OriginPoint.gameObject.transform.position) / GetDistance(CalculatePoint.Latitude, CalculatePoint.Longitude, OriginPoint.Latitude, OriginPoint.Longitude);



        double TargetZ = fLongitudeRate * (lat - OriginPoint.Latitude) + (double)OriginPoint.gameObject.transform.position.z;
        double TargetX = fLatitudeRate * (lng - OriginPoint.Longitude) + (double)OriginPoint.gameObject.transform.position.x;

        return new Vector3((float)TargetX, 1024f, (float)TargetZ);
    }
    private static double GetDistance(double lat1, double lng1, double lat2, double lng2)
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
    }    //地球半径
    static double EARTH_RADIUS = 6378.137;//km 地球半径 平均值，千米
}
