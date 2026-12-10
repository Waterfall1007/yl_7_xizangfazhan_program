using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using System;
using Newtonsoft.Json.Linq;
public class Person_zhaji : MonoBehaviour
{
    public Text name_;
    public Text type_;
    public Text sex_;
    public Text age_;
    public Text doorid_;
    public Text bumen_;
    public Text zhiwu_;
    public Text time_;

    public GameObject renxiang_img;
    public GameObject xiaoguo_img;

    public int refusttime=2;
    Queue<string> msg_que = new Queue<string>();
    void Start()
    {
        RabbitMQManager.Instance.Msg_ac += GetData;
    }

    private void GetData(string obj)
    {
         msg_que.Enqueue(obj);
    }
    void Showxiaoguo() {
        renxiang_img.gameObject.SetActive(true);
        xiaoguo_img.gameObject.SetActive(false);

    }
    void Closexioguo() {
        renxiang_img.gameObject.SetActive(false);
        xiaoguo_img.gameObject.SetActive(true);
    }
    private void FixedUpdate()
    {
        if (msg_que.Count>0)
        {
            if (coroutine!=null)
            {
                return;
            }
            else
            {
                coroutine = StartCoroutine(ShowData(msg_que.Dequeue()));
                Showxiaoguo();
            }
        }
        else
        {
            Closexioguo();
        }
    }
    int index = 0;
    Coroutine coroutine = null;
    IEnumerator ShowData(string datda) {
        Debug.LogError("MQ消息:-----------"+datda);
        JObject dada= JToken.Parse(datda) as JObject;
        try
        {
            string name_s = dada.GetValue("name").ToString();
            string departId = dada.GetValue("cardNo").ToString();
            string departName = dada.GetValue("departName").ToString();
            string receptionTime = dada.GetValue("receptionTime").ToString();
            sex_.text = dada.GetValue("gender").ToString() == "0" ? "女" : "男";
            string attendType = dada.GetValue("attendType").ToString();
            string workSn = dada.GetValue("workSn").ToString();
            string zhiwu = dada.GetValue("dutyName").ToString();


            if (attendType == "1")
            {
                type_.text = "签到";
            }
            else if (attendType == "2")
            {
                type_.text = "签退";
            }
            else
            {
                type_.text = "未知";
            }
            name_.text = name_s;

            doorid_.text = departId;
            bumen_.text = departName;
            time_.text = receptionTime;
            age_.text = workSn;
            zhiwu_.text = zhiwu;
        }
        catch (Exception)
        {

        }
       
        yield return new WaitForSeconds(refusttime);
        coroutine = null;
    }
  
    private void OnDestroy()
    {
        msg_que = null;
        RabbitMQManager.Instance.Msg_ac -= GetData;
    }
}
