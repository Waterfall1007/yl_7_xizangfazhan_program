using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Weather_Service : MonoBehaviour
{
   public static Weather_Service Instance;


   private void Awake()
   {
      if (Instance == null)
      {
         Instance = this;
      }
   }

    public class WeatherNetRequestData
    {
        public string cityName;
    }

    public void RequestWeatherInfo(Action<string> OnBack)
   {
#if EditorTest

#else
        WeatherNetRequestData weatherNetRequestData = new WeatherNetRequestData();
      weatherNetRequestData.cityName = Global.CityName;
      
      NetworkManager.Instance.GeNetPostRequest(LitJson.JsonMapper.ToJson(weatherNetRequestData)
      ,Global.ServerIP+Global.HttpUrlMethod["Weather"]
      ,OnBack);
#endif
   }

   public void RequestWeatherIcon(string weatherIconUrl, Action<Texture2D> onBack)
   {
      NetworkManager.Instance.GeNetRequestImg(weatherIconUrl,onBack);
   }
   
   
   
   
   
   
}
