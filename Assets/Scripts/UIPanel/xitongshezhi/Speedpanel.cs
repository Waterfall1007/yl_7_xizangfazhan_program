using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Speedpanel : MonoBehaviour
{
    public Slider xuanzhuan_slider;
    public Slider pingyi_slider;
    public Slider suofang_slider;

    public Text xuanzhuan_txt;
    public Text pingyi_txt;
    public Text suofang_txt;

    void Start()
    {
        InitBT();
    }

    private void InitBT()
    {

        //∂¡»°œµÕ≥≈‰÷√
        xuanzhuan_slider.value = (float)StartGame.SystemSetting.MouseRotateSpeed*100;
        pingyi_slider.value = (float)StartGame.SystemSetting.MouseDragSpeed * 100;
        suofang_slider.value = (float)StartGame.SystemSetting.MouseZoomSpeed * 100;

        xuanzhuan_txt.text = xuanzhuan_slider.value.ToString("0");
        pingyi_txt.text = pingyi_slider.value.ToString("0");
        suofang_txt.text = suofang_slider.value.ToString("0");


        xuanzhuan_slider.onValueChanged.AddListener(Setxuanzhuanslider);
        pingyi_slider.onValueChanged.AddListener(Setpingyislider);
        suofang_slider.onValueChanged.AddListener(Setsuofangslider);
    }

    private void Setsuofangslider(float arg0)
    {
        StartGame.SystemSetting.MouseZoomSpeed = FollowTrackingCamera3.zoomFactor=arg0/100;
        StartGame.Instance.WriteData(StartGame.SystemSetting);
        suofang_txt.text = arg0.ToString("0");
    }

    private void Setpingyislider(float arg0)
    {
        StartGame.SystemSetting.MouseDragSpeed = FollowTrackingCamera3.dragSpeedFactor= arg0/100;
        StartGame.Instance.WriteData(StartGame.SystemSetting);
        pingyi_txt.text = arg0.ToString("0");
    }

    private void Setxuanzhuanslider(float arg0)
    {
        StartGame.SystemSetting.MouseRotateSpeed = FollowTrackingCamera3.rotateSpeedFactor=arg0/100;
        StartGame.Instance.WriteData(StartGame.SystemSetting);
        xuanzhuan_txt.text = arg0.ToString("0");
    }
}
