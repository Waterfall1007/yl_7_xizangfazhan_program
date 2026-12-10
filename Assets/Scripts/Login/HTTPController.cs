using DG.Tweening;
using Newtonsoft.Json.Linq;
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.UI;

public class HTTPController : MonoBehaviour
{
    public static HTTPController _instance;

    void OnEnable()
    {

        Screen.sleepTimeout = SleepTimeout.NeverSleep;

        if (_instance == null)
        {
            _instance = this;
        }
        else if (_instance != this)
        {
            //Destroy(gameObject);
        }
    }

    /// <summary>
    /// post 请求 显示load遮罩
    /// </summary>
    /// <param name="_url"></param>
    /// <param name="isPost"></param>
    /// <param name="datas"></param>
    /// <param name="callback"></param>
    public void GetHttpRequest(string _url, bool isPost, string datas, Action<string> callback)
    {

        ShowLoading();

        StartCoroutine(HttpRequest(_url, isPost, datas, callback));
    }

    /// <summary>
    /// post 请求 不显示load遮罩
    /// </summary>
    /// <param name="_url"></param>
    /// <param name="isPost"></param>
    /// <param name="datas"></param>
    /// <param name="callback"></param>
    public void GetHttpRequestGe(string _url, bool isPost, string datas, Action<string> callback)
    {

        //ShowLoading();

        StartCoroutine(HttpRequest(_url, isPost, datas, callback));
    }

    public IEnumerator HttpRequest(string _url, bool isPost, string datas, Action<string> callback)
    {
        HttpWebRequest request;

        Uri url;

        byte[] _data = Encoding.UTF8.GetBytes(datas);

        if (isPost)
        {

            //设置链接
            url = new Uri(_url);
            //设置http请求
            request = (HttpWebRequest)HttpWebRequest.Create(url);
            request.Method = "POST";
            //表单数据
            _data = Encoding.UTF8.GetBytes(datas);
            //内容类型
            request.ContentType = "application/json";
            //内容长度
            request.ContentLength = datas.Length;

            //request.Headers.Add("X-Device-UUID",SystemInfo.deviceUniqueIdentifier);
            if (Global.author_token != null || !Global.author_token.Equals(""))
            {
                request.Headers.Add("author_token", Global.author_token);
            }
        }
        else//get请求
        {
            //设置链接
            url = new Uri(_url + datas);

            //设置http请求
            request = (HttpWebRequest)HttpWebRequest.Create(url);
            request.Method = "GET";
            //设置延迟
            request.Timeout = 20 * 1000;
            // 内容类型
            request.ContentType = "application/x-www-form-urlencoded";
            // 内容长度
            request.ContentLength = datas.Length;

            // request.Headers.Add("X-Device-UUID",SystemInfo.deviceUniqueIdentifier);
            if (Global.author_token != null || !Global.author_token.Equals(""))
            {
                request.Headers.Add("author_token", Global.author_token);
            }
        }

        if (isPost)
        {
            //创建流
            Stream stream = request.GetRequestStream();


            //写入数据
            stream.Write(_data, 0, _data.Length);

            stream.Close();
        }

        Debug.Log("HTTP 请求地址  ======> " + _url + " | 参数 ：" + datas);

        string content = "";
        try
        {
            //开始接收响应
            HttpWebResponse response = (HttpWebResponse)request.GetResponse();

            StreamReader reader = new StreamReader(response.GetResponseStream(), Encoding.UTF8);


            content = reader.ReadToEnd();

           
        }
        catch (Exception e)
        {
            Dictionary<bool, string> msg = new Dictionary<bool, string>();

            msg.Add(true, " 请求超时~ ");
            // dispatcher.Dispatch(MediatorEvent.ShowStringTips,msg);

            Debug.LogWarning("WebException::" + e);

        }

        yield return new WaitForEndOfFrame();



        //    Debug.Log("服务器HTTP 返回 : ======> " + content);
        Debug.LogError(content);
        /// <summary>
        /// 解析数据
        /// </summary>
        /// <returns></returns>
        /// 
        JObject jd = JToken.Parse(content) as JObject;

        //  LitJson.JsonData jd = LitJson.JsonMapper.ToObject(content);

        if (int.Parse(jd.GetValue("status").ToString()) == 200) //成功
        {
            if (callback != null)
                callback(content);
            Camera.main.transform.GetComponent<StartSceneController>().TextManager.gameObject.SetActive(false);
        }
        else  //失败
        {
            Debug.LogError(jd.GetValue("message").ToString());


            Camera.main.transform.GetComponent<StartSceneController>().TextManager.gameObject.SetActive(true);
            Camera.main.transform.GetComponent<StartSceneController>().TextManager.text = jd.GetValue("message").ToString();

        }

        HideLoading();

    }

    /// <summary>
    /// GET 请求
    /// </summary>
    /// <param name="_url"></param>
    /// <param name="datas"></param>
    /// <param name="callback"></param>
    public void GetHttpRequest(string _url, string datas, Action<string> callback)
    {

        ShowLoading();

        StartCoroutine(GetRequest(_url, datas, callback));
    }

    /// <summary>
    /// GET 请求
    /// </summary>
    /// <param name="_url"></param>
    /// <param name="datas"></param>
    /// <param name="callback"></param>
    public void GetHttpRequest_Ge(string _url, string datas, Action<string> callback)
    {


        StartCoroutine(GetRequest(_url, datas, callback));
    }

    private IEnumerator GetRequest(string _url, string datas, Action<string> callback)
    {
        string url = _url + "?" + datas;

        Debug.Log(_url + datas);

        using (UnityWebRequest webRequest = UnityWebRequest.Get(url))
        {

            if (Global.author_token != null || !Global.author_token.Equals(""))
            {
                webRequest.SetRequestHeader("author_token", Global.author_token);
            }


            //Debug.Log("Get 请求地址  ======> " + url);
            yield return webRequest.SendWebRequest();

            HideLoading();

            if (webRequest.isHttpError || webRequest.isNetworkError)
            {


                Debug.LogError(webRequest.error + "\n" + webRequest.downloadHandler.text);


            }
            else
            {
                string content = webRequest.downloadHandler.text;


                //Debug.Log("服务器HTTP 返回 : ======> " + content);

                /// <summary>
                /// 解析数据
                /// </summary>
                /// <returns></returns>
                LitJson.JsonData jd = LitJson.JsonMapper.ToObject(content);

                if ((int)jd["status"] == 200) //成功
                {
                    if (callback == null)
                    {
                        Debug.LogError("dosent hav callback ");

                    }
                    else
                    {

                        callback(content);
                    }

                }
                else  //失败
                {
                    Debug.LogError(jd["message"].ToString());


                }

            }
        }
    }


    public GameObject LoadingBG;

    public Transform[] items;

    public void ShowLoading()
    {
        //   Debug.Log("Loading .... ");

        LoadingBG.SetActive(true);
    }

    public void HideLoading()
    {
        //Debug.Log("Hide Loading !");

        foreach (Transform t in items)
        {
            if (t != null)
                t.localScale = Vector3.zero;
        }


        if (LoadingBG != null)
            LoadingBG.SetActive(false);
    }



}
