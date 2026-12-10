using System;
using System.Collections;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

/// <summary>
/// �������
/// </summary>
public class NetworkManager : UnitySinglon<NetworkManager>
{



    void Start()
    {

        //StartCoroutine(Get());
        //StartCoroutine(Post());

        //StartCoroutine(HttpPost());
    }

    #region 001 get request ����

    /// <summary>
    /// get����
    /// </summary>
    /// <param name="url"></param>
    /// <param name="data"> "siteId=" + ����</param>
    /// <param name="onback"></param>
    public void GeNetGetRequest(string url, string data, Action<string> onback)
    {
        StartCoroutine(GetRequest(url, data, onback));
    }
    public void GeNetGetRequest(string url, Action<string> onback)
    {
        StartCoroutine(GetRequest(url, onback));
    }
    private IEnumerator GetRequest(string _url, Action<string> callback)
    {
        string url = _url ;

        using (UnityWebRequest webRequest = UnityWebRequest.Get(url))
        {

            if (Global.author_token != null || !Global.author_token.Equals(""))
            {
                webRequest.SetRequestHeader("author_token", Global.author_token);
            }


            Debug.LogWarning("Get �����ַ  ======> " + url);
            yield return webRequest.SendWebRequest();

            //HideLoading();

            if (webRequest.isHttpError || webRequest.isNetworkError)
            {
                Debug.LogError(webRequest.error + "\n" + webRequest.downloadHandler.text);

            }
            else
            {
                string content = webRequest.downloadHandler.text;

                Debug.Log($"������HTTP ���� : ======> {url}+?" + content);
                /// <summary>
                /// ��������
                /// </summary>
                /// <returns></returns>
                LitJson.JsonData jd = LitJson.JsonMapper.ToObject(content);

                if ((int)jd["status"] == 200) //�ɹ�
                {
                    if (callback == null)
                    {
                        Debug.LogError("dosent hav callback ");
                    }
                    else
                    {
                        Debug.Log($"������HTTP ���� : ======> {url}+?" + content);
                        callback(content);
                    }

                }
                else  //ʧ��
                {
                    Debug.LogError(jd["message"].ToString());


                }

            }
        }
    }

    private IEnumerator GetRequest(string _url, string datas, Action<string> callback)
    {
        string url = _url + "?" + datas;

        using (UnityWebRequest webRequest = UnityWebRequest.Get(url))
        {

            if (Global.author_token != null || !Global.author_token.Equals(""))
            {
                webRequest.SetRequestHeader("author_token", Global.author_token);
            }


            Debug.LogWarning("Get �����ַ  ======> " + url);
            yield return webRequest.SendWebRequest();

            //HideLoading();

            if (webRequest.isHttpError || webRequest.isNetworkError)
            {
                Debug.LogError(webRequest.error + "\n" + webRequest.downloadHandler.text);

            }
            else
            {
                string content = webRequest.downloadHandler.text;

                Debug.Log($"������HTTP ���� : ======> {url}+?{datas}" + content);
                /// <summary>
                /// ��������
                /// </summary>
                /// <returns></returns>
                LitJson.JsonData jd = LitJson.JsonMapper.ToObject(content);

                if ((int)jd["status"] == 200) //�ɹ�
                {
                    if (callback == null)
                    {
                        Debug.LogError("dosent hav callback ");
                    }
                    else
                    {
                        Debug.Log($"������HTTP ���� : ======> {url}+?{datas}" + content);
                        callback(content);
                    }

                }
                else  //ʧ��
                {
                    Debug.LogError(jd["message"].ToString());


                }

            }
        }
    }

    public void GeNetGetRequest_token(string url, string token, string data, Action<string> onback)
    {
        StartCoroutine(GetRequest_token(url, token, data, onback));
    }

    private IEnumerator GetRequest_token(string _url, string token, string datas, Action<string> callback)
    {
        string url = _url + "?" + datas;
        Debug.LogWarning("Get �����ַ  ======> " + url + "?" + datas);

        using (UnityWebRequest webRequest = UnityWebRequest.Get(url))
        {


            webRequest.SetRequestHeader("author_token", token);



            Debug.LogWarning("Get �����ַ  ======> " + url);
            yield return webRequest.SendWebRequest();

            //HideLoading();

            if (webRequest.isHttpError || webRequest.isNetworkError)
            {
                Debug.LogError(webRequest.error + "\n" + webRequest.downloadHandler.text);

            }
            else
            {
                string content = webRequest.downloadHandler.text;

                Debug.Log($"������HTTP ���� : ======> {url}+?{datas}" + content);
                /// <summary>
                /// ��������
                /// </summary>
                /// <returns></returns>
                LitJson.JsonData jd = LitJson.JsonMapper.ToObject(content);

                if ((int)jd["status"] == 200) //�ɹ�
                {
                    if (callback == null)
                    {
                        Debug.LogError("dosent hav callback ");
                    }
                    else
                    {
                        Debug.Log($"������HTTP ���� : ======> {url}+?{datas}" + content);
                        callback(content);
                    }

                }
                else  //ʧ��
                {
                    Debug.LogError(jd["message"].ToString());


                }

            }
        }
    }

    #endregion




    IEnumerator Get(string url, Action<string> onback)
    {
        Debug.LogWarning($"request���� {url}");

        UnityWebRequest webRequest = UnityWebRequest.Get(url);

        yield return webRequest.SendWebRequest();
        //�쳣�������ܶ಩������error!=null���Ǵ���ģ��뿴�����������Բ���
        if (webRequest.isHttpError || webRequest.isNetworkError)
            Debug.Log(webRequest.error);
        else
        {
            if (onback != null)
            {
                Debug.LogWarning(webRequest.downloadHandler.text);
                onback.Invoke(webRequest.downloadHandler.text);
            }

        }

    }

    IEnumerator Post()
    {
        WWWForm form = new WWWForm();
        //��ֵ��
        form.AddField("author_token", Global.author_token);


        UnityWebRequest webRequest = UnityWebRequest.Post(
            Global.ServerIP + Global.HttpUrlMethod["HistoricalTrack"]
            , form);

        yield return webRequest.SendWebRequest();
        //�쳣�������ܶ಩������error!=null���Ǵ���ģ��뿴�����������Բ���
        if (webRequest.isHttpError || webRequest.isNetworkError)
            Debug.Log(webRequest.error);
        else
        {
            Debug.Log(webRequest.downloadHandler.text);
        }
    }

    #region 002 post request ����



    public void GeNetPostRequest(string msg, string url, Action<string> onBackCall)
    {
        StartCoroutine(HttpPost(msg, url, onBackCall));
    }

    public void GeNetPostRequest_token(string msg, string url, string token, Action<string> onBackCall)
    {
        StartCoroutine(HttpPost_token(msg, url, token, onBackCall));
    }
    private IEnumerator HttpPost_token(string msg, string url, string token, Action<string> onBackCall)
    {

        Debug.Log($"http����: {url}  {msg}  {Global.author_token}");


        //GetGPSListRequestData data = new GetGPSListRequestData();
        // data.appId = Global.AppID;
        byte[] body = Encoding.UTF8.GetBytes(msg);

        using (UnityWebRequest unityWeb = new UnityWebRequest(url
            , "POST"))
        {
            unityWeb.uploadHandler = new UploadHandlerRaw(body);


            unityWeb.SetRequestHeader("Content-Type", "application/json");

            unityWeb.SetRequestHeader("author_token", token);




            unityWeb.downloadHandler = new DownloadHandlerBuffer();

            yield return unityWeb.SendWebRequest();

            if (unityWeb.isDone)
            {

                string result = unityWeb.downloadHandler.text;

                if (onBackCall != null)
                {
                    Debug.Log($"http {url}  {msg}  ��Ӧ:<color=red> {result}<color>");
                    onBackCall(result);

                }
            }
            else
            {
                Debug.Log("Http ����ʧ��");
                Debug.Log(unityWeb.error);
            }

        };

    }


    /// <summary>
    /// 
    /// </summary>
    /// <param name="msg"></param>
    /// <param name="url">Global.ServerIP + Global.HttpUrlMethod["GPSDeviceList"]</param>
    /// <param name="???"></param>
    /// <returns></returns>
    private IEnumerator HttpPost(string msg, string url, Action<string> onBackCall)
    {

        Debug.Log($"http����: {url}  {msg}  {Global.author_token}");


        //GetGPSListRequestData data = new GetGPSListRequestData();
        // data.appId = Global.AppID;
        byte[] body = Encoding.UTF8.GetBytes(msg);

        using (UnityWebRequest unityWeb = new UnityWebRequest(url
            , "POST"))
        {
            unityWeb.uploadHandler = new UploadHandlerRaw(body);


            unityWeb.SetRequestHeader("Content-Type", "application/json");

            if (Global.author_token != null || !Global.author_token.Equals(""))
                unityWeb.SetRequestHeader("author_token", Global.author_token);

            unityWeb.downloadHandler = new DownloadHandlerBuffer();

            yield return unityWeb.SendWebRequest();

            if (unityWeb.isDone)
            {

                string result = unityWeb.downloadHandler.text;

                if (onBackCall != null)
                {
                    Debug.Log($"http {url}  {msg}  ��Ӧ:<color=red> {result}<color>");
                    onBackCall(result);


                }



            }
            else
            {
                Debug.Log("Http ����ʧ��");
                Debug.Log(unityWeb.error);
            }
        };

    }
    public void HttpPost_New(string msg, string ip, Action<string> callback)
    {
        StartCoroutine(HttoPost_new(msg, ip, callback));
    }
    IEnumerator HttoPost_new(string msg, string ip, Action<string> callback)
    {
        using (UnityWebRequest quest = UnityWebRequest.PostWwwForm(ip, msg))
        {
            quest.SetRequestHeader("Content-Type", "application/json");
            if (!string.IsNullOrEmpty(Global.author_token))
                quest.SetRequestHeader("author_token", Global.author_token);
            yield return quest.SendWebRequest();
            if (quest.isDone)
            {
                string result = quest.downloadHandler.text;
                callback(result);
            }
        }

    }

    #endregion


    #region 03. ����ͼƬ


    public void GeNetRequestImg(string _url, Action<Texture2D> onBack, bool ispinjieurl=false)
    {
        if (ispinjieurl) _url = Global.ServerIP + _url;


        Debug.LogError(_url);
        StartCoroutine(HttpRequestImage(_url, onBack));
    }

    private IEnumerator HttpRequestImage(string _url, Action<Texture2D> onBack)
    {

        using (UnityWebRequest webRequest = UnityWebRequest.Get(_url))
        {
            yield return webRequest.SendWebRequest();

            Texture2D texture = null;

            if (String.IsNullOrEmpty(webRequest.error))
            {
                int width = 1920;
                int height = 1080;
                byte[] results = webRequest.downloadHandler.data;
                texture = new Texture2D(width, height);
                texture.LoadImage(results);

                onBack(texture);

            }
            else
            {
                Debug.LogError($"{_url}  ��ȡͼƬ  ��Ӧ����");
            }

        };

    }

    #endregion
    public void DownLoadFile(string url, Action<byte[]> action) {
        StartCoroutine(DlonloadFile(url, action));
    }
    IEnumerator  DlonloadFile(string url ,Action<byte[]> action) {

        using (var webRequest = UnityWebRequest.Get(url))
        {
            webRequest.SendWebRequest();
            if (webRequest.isNetworkError || webRequest.isHttpError)
            {

                Debug.LogError(webRequest.error);
            }
            else
            {
                while (!webRequest.isDone)
                {
                    yield return 0;
                }
                if (webRequest.isDone)
                {
                    byte[] bytes = webRequest.downloadHandler.data;
                    action.Invoke(bytes);
                }
            }
        }


    }

}
