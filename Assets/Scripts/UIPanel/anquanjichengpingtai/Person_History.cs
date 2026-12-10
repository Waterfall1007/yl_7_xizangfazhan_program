using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using DG.Tweening;
public class Person_History :MonoBehaviour
{
    public Slider spped_slider;
    public UI.Dates.DatePicker datePickerl;

    public DatePickerGroup pickerGroup1;
    public DatePickerGroup pickerGroup2;
    public ChoiceTime choiceTime1;
    public ChoiceTime choiceTime2;

    public GameObject bg;

    public Button return_bt;
    public Button shouqi_bt;
    public Button play_bt;

    private bool shouqi_bool = true;

    public DOTweenAnimation tweenAnimation_left;
    public DOTweenAnimation tweenAnimation_right;

    public Transform DisplaysUI;

    public Person_History_List _Historylist;
    private void OnEnable()
    {
        InitTimeChajian();
        Show();
    }
    private void OnDisable()
    {
        Close();
    }
    void Start()
    {
        return_bt.onClick.AddListener(() => {
            PersonHistoryManager.Instance.CloseHistory();
        });
        shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
        shouqi_bt.onClick.AddListener(() =>
        {
            shouqi_bool = !shouqi_bool;
            if (shouqi_bool)
            {
                Show();
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
            }
            else
            {
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "打\n开";
                Close();

            }
        });
        play_bt.onClick.AddListener(()=> {

            PersonHistoryManager.Instance.StartHistory();
        });
    }
    void Show() {
        tweenAnimation_left?.DOPlayForward();
        tweenAnimation_right?.DOPlayForward();
    }
    void Close() {
        tweenAnimation_left?.DOPlayBackwards();
        tweenAnimation_right?.DOPlayBackwards();
    }
    void InitTimeChajian()
    {

        datePickerl. SelectedDate = DateTime.Now;
        pickerGroup1.Init(DateTime.Parse("2021-1-1 00:00:00")) ;
        pickerGroup2.Init(DateTime.Parse("2021-1-1 23:59:59"));
        choiceTime1.ShowText.text = "00:00:00";
        choiceTime2.ShowText.text = "23:59:59";
    }

}
