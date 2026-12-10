using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using DG.Tweening;
public class Vloumpanel : MonoBehaviour
{
    public Button bt_kaiguan_yinliang;
    public Button bt_kaiguan_changjing;
    public Button bt_kaiguan_meiti;

    public Sprite default_img_bt;
    public Sprite close_img_bt;

    private bool isbt_yinliang;
    private bool isbt_changjing;
    private bool isbt_meiti;

    public Slider yinliangslider;
    public Slider chabngjingslider;
    public Slider meitislider;

    public Text yinliang_txt;
    public Text changjing_txt;
    public Text meiti_txt;


    void Start()
    {
        InitBT();
        InitYinliang();
    }
    void InitYinliang() {
        //获取系统本身的设置
        //yinliangslider.value=(float) StartGame.SystemSetting.AudioVolume;
        chabngjingslider.value = (float)StartGame.SystemSetting.AudioVolume;

        yinliang_txt.text = yinliangslider.value.ToString("0");
        changjing_txt.text = chabngjingslider.value.ToString("0");
        meiti_txt.text = meitislider.value.ToString("0");

        yinliangslider.onValueChanged.AddListener(Setyinliangslider);
        chabngjingslider.onValueChanged.AddListener(Setchangjingslider);
        meitislider.onValueChanged.AddListener(Setmeitislider);
    }
    void InitBT() {
        bt_kaiguan_yinliang.onClick.AddListener(() =>
        {
            isbt_yinliang = !isbt_yinliang;
            if (isbt_yinliang)
            {
                //报警音量关闭
                bt_kaiguan_yinliang.GetComponent<Image>().sprite = close_img_bt;
                print("报警音量关闭");
            }
            else
            {
                //报警音量打开
                bt_kaiguan_yinliang.GetComponent<Image>().sprite = default_img_bt;
                print("报警音量打开");
            }
        });
        bt_kaiguan_changjing.onClick.AddListener(() =>
        {
            isbt_changjing = !isbt_changjing;
            if (isbt_changjing)
            {
                //报警音量关闭
                bt_kaiguan_changjing.GetComponent<Image>().sprite = close_img_bt;
                StartGame.SystemSetting.EnableAudioVolume = false;
                StartGame.Instance.WriteData(StartGame.SystemSetting);
                print("场景音量关闭");
            }
            else
            {
                //报警音量打开
                bt_kaiguan_changjing.GetComponent<Image>().sprite = default_img_bt;
                print("场景音量打开");
                StartGame.SystemSetting.EnableAudioVolume = true;
                StartGame.Instance.WriteData(StartGame.SystemSetting);
            }
        });
        bt_kaiguan_meiti.onClick.AddListener(() =>
        {
            isbt_meiti = !isbt_meiti;
            if (isbt_meiti)
            {
                //报警音量关闭
                bt_kaiguan_meiti.GetComponent<Image>().sprite = close_img_bt;
                print("媒体音量关闭");
            }
            else
            {
                //报警音量打开
                bt_kaiguan_meiti.GetComponent<Image>().sprite = default_img_bt;
                print("媒体音量打开");
            }
        });



    }
    private void Setmeitislider(float arg0)
    {
        //设置媒体音量大小

        meiti_txt.text = arg0.ToString("0");
    }

    private void Setchangjingslider(float arg0)
    {
        //设置场景音量大小
        StartGame.SystemSetting.AudioVolume = arg0;
        StartGame.Instance.WriteData(StartGame.SystemSetting);
        changjing_txt.text = arg0.ToString("0");
    }

    private void Setyinliangslider(float arg0)
    {
        //设置报警音量大小

        yinliang_txt.text = arg0.ToString("0");
    }
}
