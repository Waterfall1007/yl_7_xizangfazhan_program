using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Newtonsoft.Json.Linq;
using System;

public class BaseTanchuang : MonoBehaviour,UIInterface
{
    public Action closeaction;
    public Button close_bt;
    public JObject dataset;//数据
    public Transform parent;
    public void CallUIControler()
    {
       
    }

    public void Close(Action action)
    {
       
    }

    public void Show(Action action)
    {
       //开始获取数据
      //请求当个id下的数据
    }

    public virtual void onInitData()
    {

    }

    public virtual void Start()
    {
        close_bt.onClick.AddListener(() =>
        {
            closeaction?.Invoke();
            Destroy(gameObject);
        });
        //解析dataset 获取想知道的id去请求单个硬件的数据

    }
}
