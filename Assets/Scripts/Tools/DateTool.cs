using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;


/// <summary>
/// 日期工具
/// </summary>
public static class DateTool
{

    public static DateTime Time_StringConvertDateTime(string time)
    {
        if (string.IsNullOrEmpty(time))
        {
            return DateTime.Now.AddMinutes(-5);
        }
        else
        {
            DateTime dateTimeStart = TimeZone.CurrentTimeZone.ToLocalTime(new DateTime(1970, 1, 1));
            long lTime = long.Parse(time + "0000000");
            TimeSpan toNow = new TimeSpan(lTime);
            return dateTimeStart.Add(toNow);
        }

    }


    /// <summary>
    /// 获取当前时间类
    /// </summary>
    /// <returns></returns>
    public static DateTime GetCurrentTimeData()
    {
        return DateTime.Now.ToUniversalTime();
    }

    public static DateTime? String_to_DataTime(string dataString)
    {
        DateTime dateTime;
        bool tryParse = DateTime.TryParse(dataString, out dateTime);
        if (tryParse == true)
        {
            return dateTime;
        }

        return null;
    }

    /// <summary>
    /// 字符串转时间戳
    /// </summary>
    /// <param name="dataString"></param>
    /// <returns></returns>
    public static double? String_to_Timestamp(string dataString)
    {
        DateTime dateTime;
        bool tryParse = DateTime.TryParse(dataString, out dateTime);
        if (tryParse == true)
        {
            return GetTimeStamp(dateTime);
        }
        else
        {
            Debug.Log($"\"{dataString}\" 无法转化成DateTime类");
            return null;
        }
    }





    /// <summary>  
    /// 获取时间戳Timestamp    
    /// </summary>  
    /// <param name="dt"></param>  
    /// <returns></returns>  
    private static double GetTimeStamp(DateTime dt)
    {
        DateTime dateStart = new DateTime(1970, 1, 1, 8, 0, 0);
        double timeStamp = (dt - dateStart).TotalSeconds;
        return timeStamp;
    }




    /// <summary>
    /// 取时间戳，高并发情况下会有重复。想要解决这问题请使用sleep线程睡眠1毫秒。
    /// </summary>
    /// <param name="AccurateToMilliseconds">精确到毫秒</param>
    /// <returns>返回一个长整数时间戳</returns>
    public static long GetTimeStamp(DateTime dt, bool AccurateToMilliseconds = false)
    {
        if (AccurateToMilliseconds)
        {
            // 使用当前时间计时周期数（636662920472315179）减去1970年01月01日计时周期数（621355968000000000）除去（删掉）后面4位计数（后四位计时单位小于毫秒，快到不要不要）再取整（去小数点）。

            //备注：DateTime.Now.ToUniversalTime不能缩写成DateTime.Now.Ticks，会有好几个小时的误差。

            //621355968000000000计算方法 long ticks = (new DateTime(1970, 1, 1, 8, 0, 0)).ToUniversalTime().Ticks;



            return (DateTime.Now.ToUniversalTime().Ticks - 621355968000000000) / 10000;
        }
        else
        {
            //上面是精确到毫秒，需要在最后除去（10000），这里只精确到秒，只要在10000后面加三个0即可（1秒等于1000毫米）。
            return (DateTime.Now.ToUniversalTime().Ticks - 621355968000000000) / 10000000;
        }
    }


    /// <summary>
    /// 时间戳反转为时间，有很多中翻转方法，但是，请不要使用过字符串（string）进行操作，大家都知道字符串会很慢！
    /// </summary>
    /// <param name="TimeStamp">时间戳</param>
    /// <param name="AccurateToMilliseconds">是否精确到毫秒</param>
    /// <returns>返回一个日期时间</returns>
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