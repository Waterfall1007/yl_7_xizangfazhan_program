using LitJson;
using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;


public class Person_Move : MonoBehaviour
{
    public GameObject zu001;
    public string poersonID;
    [Header("时间间隔")]
    public int OnAFewMinutesOff = -5; //开始时间_第一个上几分钟

    public int OnAFewMinutesOpn = -90;//.结束时间_第二个上几分钟

    /// <summary>
    ///上次尾点请求
    /// </summary>
    public JObject gpsHistoryLastOneData = null; //记录上次的最后一点的数据
    private void Start()
    {
        zu001 = transform.Find("组001").gameObject;
    }
    public void StartRequestMove()
    {
         MoveInRealTime(GameManager.Fisttimeone, GameManager.Fisttimetwo, OnDataResponse);
     
    }
    public void EndRequestMove()
    {
        StopAllCoroutines();
    }

    private void MoveInRealTime(int starttime, int endtime, Action<string> onback)
    {//PeopleHistoricalTrack

#if EditorTest

       // string msg = $"endTime={TimeManager.GetStringSeconds(endtime)}&personId={poersonID}&startTime={TimeManager.GetStringSeconds(starttime)}";
       // Debug.LogError("MoveInRealTime:   "+msg);
       // NetworkManager.Instance.GeNetGetRequest("http://192.168.1.82:9300/vrmine/tmSafeHat/getGkxHistory", msg, onback);
        //假设有数据
        string datar = FileTool.Read(GameManager.TestPersonJson1);
        OnDataResponse(datar);
#else
        string msg = $"endTime={TimeManager.GetStringSeconds(endtime)}&personId={poersonID}&startTime={TimeManager.GetStringSeconds(starttime)}&isHistory=1";
        NetworkManager.Instance.GeNetGetRequest(Global.ServerIP + Global.HttpUrlMethod["PeopleHistoricalTrack"],msg, onback);

#endif
    }
    private void SecondMoveInRealTime()
    {
        string startTimeDataString = "";
#if EditorTest
        //DateTime startTimeData = DateTime.Now;
        if (gpsHistoryLastOneData == null)
        {
            startTimeDataString = DateTime.Now.AddSeconds(-30).ToString("yyyy-MM-dd HH:mm:ss");
        }
        else
        {
            DateTime startTimeData = TimeManager.String_to_DataTime(gpsHistoryLastOneData.GetValue("arriveTime").ToString());
            startTimeDataString = startTimeData.ToString("yyyy-MM-dd HH:mm:ss");
        }

        string endTimeString = DateTime.Now.AddSeconds(-1).ToString("yyyy-MM-dd HH:mm:ss");
         string datar = FileTool.Read(GameManager.TestPersonJson1);
        OnDataResponse(datar);

#else
        if (gpsHistoryLastOneData == null) {
            startTimeDataString = DateTime.Now.AddSeconds(-30).ToString("yyyy-MM-dd HH:mm:ss");
        }
        else
        {
            DateTime startTimeData = TimeManager.String_to_DataTime(gpsHistoryLastOneData.GetValue("arriveTime").ToString());
            startTimeDataString = startTimeData.ToString("yyyy-MM-dd HH:mm:ss");
        }
        string endTimeString = DateTime.Now.AddSeconds(-1).ToString("yyyy-MM-dd HH:mm:ss");

        string msg = $"endTime={endTimeString}&personId={poersonID}&startTime={startTimeDataString}&isHistory=1";
        NetworkManager.Instance.GeNetGetRequest(Global.ServerIP + Global.HttpUrlMethod["PeopleHistoricalTrack"],msg, OnDataResponse);


#endif
    }
    private void OnDataResponse(string data)
    {
        JObject json = null;
        JArray json0 = null;
        json = JObject.Parse(data) as JObject;
        json0 = json.GetValue("data") as JArray;

        List<DateVector3> dateVector3s = ConvertGPS.PointXYZ_method(json0);
        //请求的点数为0 且 之前从没有请求过
        if (dateVector3s.Count == 0 && gpsHistoryLastOneData == null) //第一次请求到0个数据
        {
            Debug.LogError("Invoke(nameof(StartRequestMove)");
            Invoke(nameof(StartRequestMove), 60);
        }
        else if (dateVector3s.Count == 1 && gpsHistoryLastOneData == null) //第一次请求的数据为1
        {

            gpsHistoryLastOneData = (JObject)dateVector3s[0].OBJ;


            Invoke(nameof(SecondMoveInRealTime), 2f); //延迟两秒自动请求


        }
        else if (dateVector3s.Count == 1 && gpsHistoryLastOneData != null) //第二次以上请求的数据为1
        {
       
            string gisX = gpsHistoryLastOneData.GetValue("xpoint").ToString();
            string gisY = gpsHistoryLastOneData.GetValue("ypoint").ToString();
            string pointWz = gpsHistoryLastOneData.GetValue("pointWz").ToString();
            string longTimes = gpsHistoryLastOneData.GetValue("arriveTime").ToString();
            double longTime = TimeManager.GetTimeStamp(TimeManager.String_to_DataTime(longTimes));
            DateVector3 date = new DateVector3();

            date.vector3 = ConvertGPS.PointXYZ_method(gisX, gisY, pointWz);
            date.date = longTime;
            dateVector3s.Insert(0, date);
            gpsHistoryLastOneData = (JObject)dateVector3s[0].OBJ;
            TrackPlayback(dateVector3s);

        }
        else if (dateVector3s.Count >= 2)
        {
            if ( gpsHistoryLastOneData != null)
            {
                string gisX = gpsHistoryLastOneData.GetValue("xpoint").ToString();
                string gisY = gpsHistoryLastOneData.GetValue("ypoint").ToString();
                string pointWz = gpsHistoryLastOneData.GetValue("pointWz").ToString();
                string longTimes = gpsHistoryLastOneData.GetValue("arriveTime").ToString();
                double longTime = TimeManager.GetTimeStamp(TimeManager.String_to_DataTime(longTimes));
                DateVector3 date = new DateVector3();
                date.vector3 = ConvertGPS.PointXYZ_method(gisX, gisY, pointWz);

                date.date = longTime;
                date.OBJ = gpsHistoryLastOneData;
                dateVector3s.Insert(0, date);
            }
            gpsHistoryLastOneData = (JObject)dateVector3s[dateVector3s.Count - 1].OBJ; //记录最后一个点
            TrackPlayback(dateVector3s);
        }
        else if (dateVector3s.Count == 0 && gpsHistoryLastOneData != null) //第二次以上请求的数据为0
        {
            Debug.LogError("Invoke(nameof(StartRequestMove)");
            Invoke(nameof(StartRequestMove), 60);
        }
    }

   
    Queue<DateVector3> queueDateVector3 = new Queue<DateVector3>();

    private void TrackPlayback(List<DateVector3> dateVector3s)
    {
        queueDateVector3.Clear();

       for (int i = 0; i < dateVector3s.Count/* CheckPointZang(dateVector3s).Count*/; i++)
       {
            //  Debug.LogError(dateVector3s[i].vector3 + $"----------------{dateVector3s[i].date}");
            if (dateVector3s[i].vector3!=Vector3.zero&& dateVector3s[i].vector3 != Vector3.one)
            {
                queueDateVector3.Enqueue(dateVector3s[i]);
            }
       }
       StartCoroutine(TrackPlayback(queueDateVector3, SecondMoveInRealTime));
    }

   

    IEnumerator TrackPlayback(Queue<DateVector3> queue, Action onBack)
    {
        DateVector3 startDate = null;
        startDate = queue.Dequeue();
        while (queue.Count >= 1)
        {
            DateVector3 endDate = queue.Dequeue();
            // long playbackStartTime = (long)(startDate.date) / 1000;
            long playbackStartTime = (long)(startDate.date);
            Vector3 playbackStartPosition = startDate.vector3;

            //long playbackEndTime = (long)(endDate.date) / 1000;
            long playbackEndTime = (long)(endDate.date) ;
            
            Vector3 playbackEndPosition = endDate.vector3;
        

            Vector3 playbackSpeed = (playbackEndPosition - playbackStartPosition) /
                                    (playbackEndTime - playbackStartTime);

            double playbackCurrentTime = playbackStartTime;

            Vector3 playbackCurrentPosition = playbackStartPosition;

            while (playbackCurrentTime < playbackEndTime)
            {
                Vector3 temMoveValue = Time.deltaTime * playbackSpeed;

                playbackCurrentPosition = temMoveValue + playbackCurrentPosition;

                //方向向量
                Vector3 direct = playbackCurrentPosition - this.transform.position;
                //方向转旋转
                Vector3 eulerAngles = Quaternion.FromToRotation(Vector3.forward, direct).eulerAngles;
                //旋转的x设置为0
                Vector3 newEulerAngles = new Vector3(0, eulerAngles.y, 0);


                //插值旋转    非匀速转向target的位置。（人物运动看起来比较合理）
                this.transform.rotation = Quaternion.Slerp(this.transform.rotation,
                    Quaternion.Euler(newEulerAngles)
                    , Time.deltaTime);

                //当初始值跟目标角度小于2，就将目标角度赋值给初始角度，让旋转角度是我们需要的角度
                if (Quaternion.Angle(this.transform.rotation, Quaternion.Euler(newEulerAngles)) < 2)
                {
                    this.transform.rotation = Quaternion.Euler(newEulerAngles);
                }

                this.transform.position = playbackCurrentPosition;

                //UnityEngine.UI.Image transform1 = transform.GetChild(1).GetComponent<Pro_old>().blood;
                // Transform transform2 = transform1.transform.GetChild(1);
                // if (transform2.childCount >= 1) {
                //     if (transform1.GetComponent<Bubble>().KID == kDeviceIdentifier.SB_PersonSurveillance)
                //     {
                //         transform2.GetChild(0).GetComponent<BaseTanchuang>().
                //     }  
                // }
                double timeAdd = Time.deltaTime;
                playbackCurrentTime += timeAdd;

                yield return null;
            }
            startDate = endDate;
        }
        onBack.Invoke();
    }
}
