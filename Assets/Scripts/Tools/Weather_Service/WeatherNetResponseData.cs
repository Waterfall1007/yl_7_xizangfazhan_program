using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class WeatherNetResponseData 
{
    //状态码
    public int status{ get; set; }

    //状态消息
    public string message { get; set; }

    //状态bool
    public bool ok { get; set; }

    //城市信息
    public CityData data { get; set; }
}

public class CityData
{
    //天气情况
    public string wea { get; set; }

    //城市名称
    public string city { get; set; }

    //天气图片url
    public string wea_img { get; set; }

    //温度
    public string tem { get; set; }
    
    public string wea_imgName { get; set; }
    
    

}