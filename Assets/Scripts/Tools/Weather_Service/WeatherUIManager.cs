using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class WeatherUIManager : MonoBehaviour
{
    public Text weatherTag;
    public Text weatherNum;
    public Text DF;
    public Image weatherImag;



    public void ReflushWeatherText(string weatherNum, string weatherTag)
    {
        this.DF.text = Global.CityName;
        this.weatherTag.text = weatherTag;
        this.weatherNum.text = weatherNum;
       
        
    }

    public void ReflushWeatherImg(Texture2D img)
    {
        Sprite sprite = Sprite.Create(img,new Rect(0,0, img.width, img.height),new Vector2(0.5f,0.5f) );

        weatherImag.sprite = sprite;
    }
    
    
}
