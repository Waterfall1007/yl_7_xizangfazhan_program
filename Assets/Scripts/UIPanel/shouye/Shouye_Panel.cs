using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using DG.Tweening;
using UnityEngine.UI;
public class Shouye_Panel : PanelBase
{
   
    public Jinriqingkuang jinriqingkuang;
    public Kaicaiwanchengqingkuang kaicaiwanchengqingkuang;

    public Kaicailiangtongji     kaicailiangtongji;

    public Button shouqi_bt;
    private bool shouqi_bool=true;

    public float refushTime = 5f;

    public Text infoText;


    public string getInfoContent()
    {

      return   FileTools.ReadFileNoEncr(@Application.streamingAssetsPath + "/企业介绍.txt");
    
    }

    public override void Start()
    {
        base.Start();


        infoText.text = getInfoContent();


        Show(null);
        //GetData();
        shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
        shouqi_bt.onClick.AddListener(()=> {
            shouqi_bool = !shouqi_bool;
            if (shouqi_bool)
            {
                Show(null);
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "收\n起";
            }
            else
            {
                shouqi_bt.transform.GetChild(0).GetComponent<Text>().text = "打\n开";
                Close(null);
            }
        });
    }

    private void GetData()
    {
        StartCoroutine(RefushData());
    }
    IEnumerator RefushData() {

        while (true)
        {
            kaicailiangtongji.GetData();
            yield return new WaitForSeconds(refushTime);
        }
    }
}
