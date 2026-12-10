using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class WeatherAllManager : MonoBehaviour
{
    public static WeatherAllManager Instance;


    public WeatherUIManager _weatherUiManager;

    public string currentWeatherTag=string.Empty;
    
    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
        }
    }


    private void Start()
    {
#if EditorTest
#else
        ReflushWeatherInfo();
        // 每隔一个小时刷新一下天气
        InvokeRepeating("ReflushWeatherInfo", 3f * 60f * 60f, 3f * 60f * 60f);
#endif
    }
    
    
    void OnDisable()
    {
        //结束所有Invoke
        CancelInvoke("ReflushWeatherInfo");
    }



    public void ReflushWeatherInfo()
    {
        Weather_Service.Instance.RequestWeatherInfo(OnGetWeatherData);
        
        
    }

    public void OnGetWeatherData(string data)
    {
        WeatherNetResponseData weatherNetResponseData = LitJson.JsonMapper.ToObject<WeatherNetResponseData>(data);
        if (weatherNetResponseData == null)
        {
            Debug.Log($"天气装换成数据模型失败   {weatherNetResponseData.data.wea_imgName}  !!"+ Global.HttpUrlMethod["Weather"]);
         
            return;
        }
       

        if (this.currentWeatherTag.Equals(weatherNetResponseData.data.wea) == false)
        {
            this.currentWeatherTag = weatherNetResponseData.data.wea;
            
            
            
            _weatherUiManager.ReflushWeatherText(weatherNetResponseData.data.tem,weatherNetResponseData.data.wea);
            
            Weather_Service.Instance.RequestWeatherIcon(Global.ServerIP+weatherNetResponseData.data.wea_img,OnGetWeatherImg);
            
        }
        
        
    }

    public void OnGetWeatherImg(Texture2D img)
    {
        //ToDo UI层刷新天气图片
        _weatherUiManager.ReflushWeatherImg(img);
    }
    
    
}
