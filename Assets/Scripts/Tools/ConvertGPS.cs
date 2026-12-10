using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using System;
using Object = UnityEngine.Object;
using Newtonsoft.Json.Linq;

public class ConvertGPS : MonoBehaviour
{




    private static double pi = 3.1415926535897932384626;
    private static double a = 6378245.0;
    private static double ee = 0.00669342162296594323;
    private static double bd_pi = 3.14159265358979324 * 3000.0 / 180.0;

    static Boolean outOfChina(double lat, double lon)
    {
        if (lon < 72.004 || lon > 137.8347)
            return true;
        if (lat < 0.8293 || lat > 55.8271)
            return true;
        return false;
    }

    static double transformLat(double x, double y)
    {
        double ret = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y
                     + 0.2 * Math.Sqrt(Math.Abs(x));
        ret += (20.0 * Math.Sin(6.0 * x * pi) + 20.0 * Math.Sin(2.0 * x * pi)) * 2.0 / 3.0;
        ret += (20.0 * Math.Sin(y * pi) + 40.0 * Math.Sin(y / 3.0 * pi)) * 2.0 / 3.0;
        ret += (160.0 * Math.Sin(y / 12.0 * pi) + 320 * Math.Sin(y * pi / 30.0)) * 2.0 / 3.0;
        return ret;
    }

    static double transformLon(double x, double y)
    {
        double ret = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1
            * Math.Sqrt(Math.Abs(x));
        ret += (20.0 * Math.Sin(6.0 * x * pi) + 20.0 * Math.Sin(2.0 * x * pi)) * 2.0 / 3.0;
        ret += (20.0 * Math.Sin(x * pi) + 40.0 * Math.Sin(x / 3.0 * pi)) * 2.0 / 3.0;
        ret += (150.0 * Math.Sin(x / 12.0 * pi) + 300.0 * Math.Sin(x / 30.0
                                                                   * pi)) * 2.0 / 3.0;
        return ret;
    }

    /** 
* 84 to 火星坐标系 (GCJ-02) World Geodetic System ==> Mars Geodetic System 
*  
* @param lat 
* @param lon 
* @return 
*/

    public static PointLatLng gps84_To_Gcj02(PointLatLng Gpoint)
    {
        if (outOfChina(Gpoint.Lat, Gpoint.Lng))
        {
            return new PointLatLng(0, 0);
        }

        double dLat = transformLat(Gpoint.Lng - 105.0, Gpoint.Lat - 35.0);
        double dLon = transformLon(Gpoint.Lng - 105.0, Gpoint.Lat - 35.0);
        double radLat = Gpoint.Lat / 180.0 * pi;
        double magic = Math.Sin(radLat);
        magic = 1 - ee * magic * magic;
        double sqrtMagic = Math.Sqrt(magic);
        dLat = (dLat * 180.0) / ((a * (1 - ee)) / (magic * sqrtMagic) * pi);
        dLon = (dLon * 180.0) / (a / sqrtMagic * Math.Cos(radLat) * pi);
        double mgLat = Gpoint.Lat + dLat;
        double mgLon = Gpoint.Lng + dLon;
        return new PointLatLng(mgLat, mgLon);
    }

    static PointLatLng transform(PointLatLng Gpoint)
    {
        if (outOfChina(Gpoint.Lat, Gpoint.Lng))
        {
            return new PointLatLng(Gpoint.Lat, Gpoint.Lng);
        }

        double dLat = transformLat(Gpoint.Lng - 105.0, Gpoint.Lat - 35.0);
        double dLon = transformLon(Gpoint.Lng - 105.0, Gpoint.Lat - 35.0);
        double radLat = Gpoint.Lat / 180.0 * pi;
        double magic = Math.Sin(radLat);
        magic = 1 - ee * magic * magic;
        double sqrtMagic = Math.Sqrt(magic);
        dLat = (dLat * 180.0) / ((a * (1 - ee)) / (magic * sqrtMagic) * pi);
        dLon = (dLon * 180.0) / (a / sqrtMagic * Math.Cos(radLat) * pi);
        double mgLat = Gpoint.Lat + dLat;
        double mgLon = Gpoint.Lng + dLon;
        return new PointLatLng(mgLat, mgLon);
    }

    /** 
 * * 火星坐标系 (GCJ-02) to 84 * * @param lon * @param lat * @return 
 * */
    public static PointLatLng gcj02_To_Gps84(PointLatLng Gpoint)
    {
        PointLatLng gps = transform(Gpoint);
        double lontitude = Gpoint.Lng * 2 - gps.Lng;
        double latitude = Gpoint.Lat * 2 - gps.Lat;
        return new PointLatLng(latitude, lontitude);
    }

    /** 
 * 火星坐标系 (GCJ-02) 与百度坐标系 (BD-09) 的转换算法 将 GCJ-02 坐标转换成 BD-09 坐标 
 *  
 * @param gg_lat 
 * @param gg_lon 
 */
    public static PointLatLng gcj02_To_Bd09(PointLatLng Gpoint)
    {
        double x = Gpoint.Lng, y = Gpoint.Lat;
        double z = Math.Sqrt(x * x + y * y) + 0.00002 * Math.Sin(y * bd_pi);
        double theta = Math.Atan2(y, x) + 0.000003 * Math.Cos(x * bd_pi);
        double bd_lon = z * Math.Cos(theta) + 0.0065;
        double bd_lat = z * Math.Sin(theta) + 0.006;
        return new PointLatLng(bd_lat, bd_lon);
    }

    /** 
* * 火星坐标系 (GCJ-02) 与百度坐标系 (BD-09) 的转换算法 * * 将 BD-09 坐标转换成GCJ-02 坐标 * * @param 
* bd_lat * @param bd_lon * @return 
*/
    public static PointLatLng bd09_To_Gcj02(PointLatLng bdPoint)
    {
        double x = bdPoint.Lng - 0.0065, y = bdPoint.Lat - 0.006;
        double z = Math.Sqrt(x * x + y * y) - 0.00002 * Math.Sin(y * bd_pi);
        double theta = Math.Atan2(y, x) - 0.000003 * Math.Cos(x * bd_pi);
        double gg_lon = z * Math.Cos(theta);
        double gg_lat = z * Math.Sin(theta);

        //  WriteLocalLog.WriteTxt($"后  lon: {gg_lon}   lat: {gg_lat}");
        //  WriteLocalLog.WriteTxt($"前↑ lon: {bdPoint.Lng}   lat: {bdPoint.Lat}");
        return new PointLatLng(gg_lat, gg_lon);
    }

    /** 
 * (BD-09)-->84 
 * @param bd_lat 
 * @param bd_lon 
 * @return 
 */
    public static PointLatLng bd09_To_Gps84(PointLatLng bdPoint)
    {

        PointLatLng gcj02 = bd09_To_Gcj02(bdPoint);
        PointLatLng map84 = gcj02_To_Gps84(gcj02);
        return map84;

    }

    /** 
 * 84-->(BD-09)
 * @param bd_lat 
 * @param bd_lon 
 * @return 
 */
    public static PointLatLng Gps84_To_bd09(PointLatLng gpsPoint)
    {
        PointLatLng gcj02 = gps84_To_Gcj02(gpsPoint);
        PointLatLng bd09 = gcj02_To_Bd09(gcj02);
        return bd09;

    }

    public static Vector3 PointGps(string variableLongitude, string variableLatitude)
    {
        if (string.IsNullOrEmpty(variableLongitude) || string.IsNullOrEmpty(variableLatitude))
        {
            Vector3 v = new Vector3(0, 1024, 0);
            return GPSTool.SetHeight(v);
        }
        double lat = Convert.ToDouble(variableLatitude);
        double lng = Convert.ToDouble(variableLongitude);
        PointLatLng pointLatLng = new PointLatLng(lat, lng);
        // PointLatLng bd09ToGcj02 = ConvertGPS.gps84_To_Gcj02(pointLatLng);
        Vector3 worldPos = LongitudeAndLatitudeManager.Instance.GetWorldPos(pointLatLng.Lat, pointLatLng.Lng);
        Vector3 vector3 = GPSTool.SetHeight(worldPos);
        return vector3;
    }

    /// <summary>
    /// 新的转换坐标方法(光可巡)
    /// </summary>
    /// <param name="cacheGisX">距离原点的x</param>
    /// <param name="cacheGisY">距离原点的y</param>
    /// <param name="pointWz">在那个巷道</param>
    /// <returns></returns>
    public static Vector3 PointXYZ_method(string cacheGisX, string cacheGisY,string layername) {
        if (string.IsNullOrEmpty(cacheGisX) || string.IsNullOrEmpty(cacheGisY))
        {
            Vector3 v = new Vector3(0, 3000, 0);
            return v;
        }
        double cacheGisX_d = Convert.ToDouble(cacheGisX);
        double cacheGisY_d = Convert.ToDouble(cacheGisY);
        Vector3 worldPos= PointXYZ.Instance.ChangeRealXY(cacheGisX_d, cacheGisY_d);
        Vector3 vector3 = GPSTool.SetHightXYZ(worldPos, layername);
        return vector3;
    }

    public static List<DateVector3> PointXYZ_method(JArray array)
    {
        List<DateVector3> points = new List<DateVector3>();
        for (int i = 0; i < array.Count; i++)
        {
            JObject keys= array[i] as JObject;
            // string cacheGisX= keys.GetValue("gisX").ToString();
            string cacheGisX = keys.GetValue("xpoint").ToString();
            // string cacheGisY = keys.GetValue("gisY").ToString();
            string cacheGisY = keys.GetValue("ypoint").ToString();
            string pointWz = keys.GetValue("pointWz").ToString();
            // string longTime=  keys.GetValue("longTime").ToString();
            string longTime = keys.GetValue("arriveTime").ToString();
            if (!string.IsNullOrEmpty(cacheGisX) && !string.IsNullOrEmpty(cacheGisY))
            {
                double cacheGisX_d = Convert.ToDouble(cacheGisX);
                double cacheGisY_d = Convert.ToDouble(cacheGisY);
                Vector3 worldPos = PointXYZ.Instance.ChangeRealXY(cacheGisX_d, cacheGisY_d);
                //Debug.LogError(worldPos);

               // GameObject  ga= GameObject.CreatePrimitive(PrimitiveType.Cube);
               // ga.transform.position = worldPos;
               // ga.transform.SetParent(ModelManager.Instance.CreateGame.transform);

                Vector3 vector3 = GPSTool.SetHightXYZ(worldPos, pointWz);

                if (vector3!=Vector3.one&&vector3 != Vector3.zero)
                {
                    DateVector3 dv = new DateVector3();
                    dv.vector3 = vector3;
                    // dv.date = double.Parse(longTime);
                    dv.date = TimeManager.GetTimeStamp(TimeManager.String_to_DataTime(longTime));
                    dv.OBJ = keys;
                    points.Add(dv);
                }
                else
                {
                  //  Debug.LogError("点位不在巷道上: ");
                }
            }
        }
        return points;
    }
}
public class PointLatLng
{
    public double Lat;
    public double Lng;


    public PointLatLng(double Lat, double Lng)
    {
        this.Lat = Lat;
        this.Lng = Lng;
    }
}

public class GPSTool
{
    private static bool successOne = false;


    /// <summary>
    /// 向上偏移
    /// </summary>
    private static float addHeight = 0f;

    /// <summary>
    /// 设置高度
    /// </summary>
    /// <param name="position"></param>
    /// <returns></returns>
    public static Vector3 SetHeight(Vector3 position)
    {
        Ray m_Height_ray = new Ray(new Vector3(position.x, 3000f, position.z), Vector3.down);
        RaycastHit[] arr_height_hit;

        arr_height_hit = Physics.RaycastAll(m_Height_ray, Mathf.Infinity);
     
        for (int i = arr_height_hit.Length - 1; i >= 0; i--)
        {
            //Debug.Log(arr_height_hit[i].collider.gameObject.name);
            if ((arr_height_hit[i].collider.gameObject.layer == LayerMask.NameToLayer("Terrain"))
                ||(arr_height_hit[i].collider.gameObject.layer == LayerMask.NameToLayer("HongPei")))
            {
                //Debug.Log(arr_height_hit[i].collider.gameObject.name);

                //Debug.DrawRay(new Vector3(position.x,3000f,position.z)
                //   ,new Vector3(arr_height_hit[i].point.x,arr_height_hit[i].point.y+0.5f,arr_height_hit[i].point.z)- new Vector3(position.x,3000f,position.z)
                //   ,Color.red);

                return new Vector3(arr_height_hit[i].point.x, arr_height_hit[i].point.y + addHeight,
                    arr_height_hit[i].point.z);


                //Debug.LogError("v3Temp ="+ v3Temp+ "                       arr_height_hit[i] ="+ arr_height_hit[i].collider.gameObject);
            }
        }
    

        return position;
    }
    public static Vector3 SetHightXYZ(Vector3 vector,string layername) {
        Ray m_Height_ray = new Ray(new Vector3(vector.x, 6000f, vector.z), Vector3.down);
       
        RaycastHit[] arr_height_hit;

        arr_height_hit = Physics.RaycastAll(m_Height_ray, Mathf.Infinity);

        for (int i = arr_height_hit.Length - 1; i >= 0; i--)
        {
            //if(arr_height_hit[i].collider.gameObject.GetComponent<PiPeiHangdao>().hangdao== layername)
            if (arr_height_hit[i].collider.gameObject.layer == LayerMask.NameToLayer(layername))
            {
                Debug.DrawLine(new Vector3(vector.x, 6000f, vector.z), new Vector3(arr_height_hit[i].point.x, arr_height_hit[i].point.y + addHeight,
                    arr_height_hit[i].point.z),Color.red,5000f);
                
                return new Vector3(arr_height_hit[i].point.x, arr_height_hit[i].point.y + addHeight,
                    arr_height_hit[i].point.z);
            }
        }
        return Vector3.one;
    }

    /// <summary>
    /// 设置高度
    /// </summary>
    /// <param name="lat"></param>
    /// <param name="lan"></param>
    /// <returns></returns>
    public static Vector3 SetHeight(string lat, string lan)
    {
        double currentLat = double.Parse(lat);
        double currentLang = double.Parse(lan);
        PointLatLng pointLatLng = new PointLatLng(currentLat, currentLang);

        //PointLatLng bd09ToGcj02 = ConvertGPS.gps84_To_Gcj02(pointLatLng);
        Vector3 worldPos =
                            LongitudeAndLatitudeManager.Instance.GetWorldPos(pointLatLng.Lat, pointLatLng.Lng);


        return GPSTool.SetHeight(worldPos);
    }

    /// <summary>
    /// gps响应数据 转成 坐标列表
    /// </summary>
    /// <param name="gpsHistoryData"></param>
    /// <returns></returns>
    public static List<Vector3> GPSHistoryData_to_List(JArray gpsHistoryData)
    {
        List<Vector3> list = new List<Vector3>();
        foreach (JObject gpsHistoryOneData in gpsHistoryData)
        {
            Vector3 vector3 = SetHeight(gpsHistoryOneData.GetValue("lat").ToString(), gpsHistoryOneData.GetValue("lon").ToString());
            if (Mathf.Abs(vector3.x) > 18000f || Mathf.Abs(vector3.z) > 18000f)
            {
                continue;
            }
            list.Add(vector3);
        }

        return list;
    }
    /// <summary>
    /// gps响应数据 转成 坐标列表
    /// </summary>
    /// <param name="gpsHistoryData"></param>
    /// <returns></returns>
    public static Dictionary<JObject, Vector3> GPSHistoryData_to_Dictionary(JArray gpsHistoryData)
    {
        Dictionary<JObject, Vector3> list = new Dictionary<JObject, Vector3>();
        foreach (JObject gpsHistoryOneData in gpsHistoryData)
        {
            Vector3 vector3 = SetHeight(gpsHistoryOneData.GetValue("lat").ToString(), gpsHistoryOneData.GetValue("lon").ToString());
            if (Mathf.Abs(vector3.x) > 18000f || Mathf.Abs(vector3.z) > 18000f)
            {
                continue;
            }
            list.Add(gpsHistoryOneData, vector3);
        }

        return list;
    }

    /// <summary>
    /// gps响应数据 转成 坐标列表
    /// </summary>
    /// <param name="gpsHistoryData"></param>
    /// <returns></returns>
    public static List<DateVector3> GPSHistoryData_to_DateVector3List(JArray gpsHistoryData)
    {
        List<DateVector3> list = new List<DateVector3>();
        foreach (JObject gpsHistoryOneData in gpsHistoryData)
        {
            DateVector3 detaVector3 = new DateVector3();
            detaVector3.vector3 = SetHeight(gpsHistoryOneData.GetValue("lat").ToString(), gpsHistoryOneData.GetValue("lon").ToString());
            if (Mathf.Abs(detaVector3.vector3.x) > 18000f || Mathf.Abs(detaVector3.vector3.z) > 18000f)
            {
                Debug.Log("位置超出18000");
                continue;
            }


            detaVector3.date = DateTool.String_to_Timestamp(gpsHistoryOneData.GetValue("gtStr").ToString());
            detaVector3.OBJ = gpsHistoryOneData;



            list.Add(detaVector3);
        }

        return list;
    }




    public static DateVector3 GPSOneHistoryData_to_DateVector3(JObject gpsHistoryOneData)
    {
        if (gpsHistoryOneData == null)
        {
            Debug.Log("空值无法转化成坐标....");
        }

        DateVector3 detaVector3 = new DateVector3();

        //        Debug.Log($"gpsHistoryOneData.lat : {gpsHistoryOneData.lat}    gpsHistoryOneData.lang : {gpsHistoryOneData.lang} ");
        detaVector3.vector3 = SetHeight(gpsHistoryOneData.GetValue("lat").ToString(), gpsHistoryOneData.GetValue("lon").ToString());

        detaVector3.date = DateTool.String_to_Timestamp(gpsHistoryOneData.GetValue("gtStr").ToString());
        detaVector3.OBJ = gpsHistoryOneData;


        return detaVector3;
    }




    /// <summary>
    /// 人员gps响应数据 转成 坐标列表
    /// </summary>
    /// <param name="gpsHistoryData"></param>
    /// <returns></returns>
    public static List<DateVector3> PersonHistoryData_to_DateVector3List(JArray gpsHistoryData)
    {
        List<DateVector3> list = new List<DateVector3>();
        foreach (JObject gpsHistoryOneData in gpsHistoryData)
        {
            DateVector3 detaVector3 = new DateVector3();
            detaVector3.vector3 = SetHeight(gpsHistoryOneData.GetValue("lat").ToString(), gpsHistoryOneData.GetValue("lon").ToString());
            if (Mathf.Abs(detaVector3.vector3.x) > 18000f || Mathf.Abs(detaVector3.vector3.z) > 18000f)
            {
                Debug.Log("位置超出18000");
                continue;
            }


            detaVector3.date = double.Parse(gpsHistoryOneData.GetValue("longTime").ToString());
            detaVector3.OBJ = gpsHistoryOneData;



            list.Add(detaVector3);
        }

        return list;
    }




    public static DateVector3 PersonOneHistoryData_to_DateVector3(JObject gpsHistoryOneData)
    {
        if (gpsHistoryOneData == null)
        {
            Debug.Log("空值无法转化成坐标....");
        }

        DateVector3 detaVector3 = new DateVector3();

        //        Debug.Log($"gpsHistoryOneData.lat : {gpsHistoryOneData.lat}    gpsHistoryOneData.lang : {gpsHistoryOneData.lang} ");
        detaVector3.vector3 = SetHeight(gpsHistoryOneData.GetValue("lat").ToString(), gpsHistoryOneData.GetValue("lon").ToString());

        detaVector3.date = double.Parse(gpsHistoryOneData.GetValue("longTime").ToString());
        detaVector3.OBJ = gpsHistoryOneData;


        return detaVector3;
    }


    /// <summary>
    /// gps响应数据 转成 坐标列表
    /// </summary>
    /// <param name="gpsHistoryData"></param>
    /// <returns></returns>
    public static List<Vector3> PersonGPSHistoryData_to_List(JArray gpsHistoryData)
    {
        List<Vector3> list = new List<Vector3>();
        foreach (JObject gpsHistoryOneData in gpsHistoryData)
        {
            Vector3 vector3 = SetHeight(gpsHistoryOneData.GetValue("lat").ToString(), gpsHistoryOneData.GetValue("lon").ToString());
            if (Mathf.Abs(vector3.x) > 18000f || Mathf.Abs(vector3.z) > 18000f)
            {
                continue;
            }
            list.Add(vector3);
        }

        return list;
    }
}





public class LongitudeAndLatitude : MonoBehaviour
{
    //经度
    [Header("纬度")]
    public double Latitude;

    //纬度
    [Header("经度")]
    public double Longitude;

    //高度
    [Header("高度")]
    public double Height;
}
