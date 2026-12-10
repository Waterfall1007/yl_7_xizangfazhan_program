using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TimeManager : MonoBehaviour
{
    public static string GetStringSeconds(int num)
    {
        DateTime dateTime = DateTime.Now.AddSeconds(num);
        return dateTime.ToString("yyyy-MM-dd HH:mm:ss");
    }
    public static DateTime String_to_DataTime(string dataString)
    {
        DateTime dateTime;
        bool tryParse = DateTime.TryParse(dataString, out dateTime);
        if (tryParse == true)
        {
            return dateTime;
        }
        else
        {
            return dateTime;
        }
    }
    public static int GetTimeStamp(DateTime dt)// 获取时间戳Timestamp  
    {
        DateTime dateStart = new DateTime(1970, 1, 1, 8, 0, 0);
        int timeStamp = Convert.ToInt32((dt - dateStart).TotalSeconds);
        return timeStamp;
    }
    public static DateTime GetTime(long TimeStamp, bool AccurateToMilliseconds = false)
    {
        DateTime startTime = TimeZoneInfo.ConvertTime(new DateTime(1970, 1, 1, 0, 0, 0, DateTimeKind.Utc), TimeZoneInfo.Local);

        //  DateTime dt = startTime.AddSeconds(TimeStamp / 1000);

        if (AccurateToMilliseconds)
        {
            return startTime.AddSeconds(TimeStamp / 1000);
        }
        else
        {
            return startTime.AddSeconds(TimeStamp);
        }
    }
}
