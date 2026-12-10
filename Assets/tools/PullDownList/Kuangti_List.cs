using Newtonsoft.Json.Linq;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class Kuangti_List : SBList
{
    public Transform HiddenEquipment;
    public Sprite arrowDown;
    public Sprite arrowRight;
    private string model_paeh = GameManager.KuangtiModelPath;
    public override void Awake()
    {
        base.Awake();
    }

    private void Start()
    {
        zanwushuju.SetActive(false);
        try { Init("矿体列表"); }
        catch (System.Exception __e) { Debug.LogError("[Kuangti_List] Init failed: " + __e); if (zanwushuju != null) zanwushuju.SetActive(true); }
      
        string data = FileTool.Read(model_paeh);
        JObject model_info = JToken.Parse(data) as JObject;
        string FatherName = model_info.GetValue("FatherName").ToString();
        Transform grandFatherName_trans = ModelManager.Instance.ModelPath_kuangti;
        JArray FatherData = model_info.GetValue("FatherData") as JArray;
        for (int i = 0; i < FatherData.Count; i++)
        {
            JObject itemdata = FatherData[i] as JObject;
            string fathername = itemdata.GetValue("Name").ToString();

            Transform fatherTrans = grandFatherName_trans == null ? null : grandFatherName_trans.Find(fathername);
            Init(fathername);
            GameObject game = itemPanelList[itemPanelList.Count - 1];
            //game.transform.GetChild(0).GetComponent<Button>().onClick.AddListener(() => AddlistenerBt(fathername));
            ItemPanel item= game.GetComponent<ItemPanel>();
            item.KID = kDeviceIdentifier.SB_Model_NoPosition;
            item.game_sctive = fatherTrans == null ? null : fatherTrans.gameObject;
            
        }
    }
   
    private void AddlistenerBt(string fathername)
    {
       
       // if (model_trans_dic.ContainsKey(fathername))
       // {
       //
       //       Transform trans=  model_trans_dic[fathername];
       //         //修改摄像机位置
       //         Camera.main.GetComponent<FollowTrackingCamera3>().ChangeState(new Vector3(40,0,0),trans.position,50f,CameraState.FocuseTarget);
       //
       // }
       
    }
    private bool __laid;
    private const float __rowH = 32.1f;
    private const float __padTop = 9f;
    private const float __iconH = 19.1f;

    void LateUpdate()
    {
        if (__laid) return;
        if (transform.childCount == 0) return;
        __laid = true;

        var cr = (RectTransform)transform;
        int n = transform.childCount;

        for (int i = 0; i < n; i++)
        {
            var r = transform.GetChild(i) as RectTransform;
            if (r == null) continue;
            r.anchorMin = new Vector2(0f, 1f);
            r.anchorMax = new Vector2(1f, 1f);
            r.pivot = new Vector2(0.5f, 1f);
            r.sizeDelta = new Vector2(0f, __rowH);
            r.anchoredPosition = new Vector2(0f, -__padTop - i * __rowH);
            r.localScale = Vector3.one;

            float chk = (i == 0) ? 11.7f : 67.0f;
            float txt = (i == 0) ? 67.8f : 108.4f;
            float iconY = -(__rowH - __iconH) * 0.5f;
            var cp = r.Find("ContentPanel");
            if (cp == null) continue;

            var tg = cp.Find("Toggle") as RectTransform;
            if (tg != null)
            {
                tg.anchorMin = new Vector2(0f, 1f);
                tg.anchorMax = new Vector2(0f, 1f);
                tg.pivot = new Vector2(0f, 1f);
                tg.sizeDelta = new Vector2(__iconH, __iconH);
                tg.anchoredPosition = new Vector2(chk, iconY);
            }
            var tx = cp.Find("Text") as RectTransform;
            if (tx != null)
            {
                tx.anchorMin = new Vector2(0f, 1f);
                tx.anchorMax = new Vector2(0f, 1f);
                tx.pivot = new Vector2(0f, 1f);
                tx.sizeDelta = new Vector2(140f, __rowH);
                tx.anchoredPosition = new Vector2(txt, 0f);
            }
        }
        cr.sizeDelta = new Vector2(cr.sizeDelta.x, __padTop + n * __rowH);

        // ---- expand / collapse arrow, parent row only ----
        if (n < 2) return;
        var root = transform.GetChild(0) as RectTransform;
        if (root == null) return;
        var ip = root.GetComponent<ItemPanel>();
        var arrow = root.Find("ContentPanel/ArrowButton") as RectTransform;

        for (int k = 1; k < n; k++)
        {
            var c = transform.GetChild(k).Find("ContentPanel/ArrowButton");
            if (c != null) c.gameObject.SetActive(false);
        }
        if (arrow == null) return;

        arrow.gameObject.SetActive(true);
        arrow.anchorMin = new Vector2(0f, 1f);
        arrow.anchorMax = new Vector2(0f, 1f);
        arrow.pivot = new Vector2(0f, 1f);
        arrow.sizeDelta = new Vector2(__iconH, __iconH);
        arrow.anchoredPosition = new Vector2(36.15f, -(__rowH - __iconH) * 0.5f);
        arrow.localScale = Vector3.one;

        Sprite dn = arrowDown != null ? arrowDown : (ip != null ? ip.down : null);
        Sprite rt = arrowRight != null ? arrowRight : (ip != null ? ip.right : null);

        var img = arrow.GetComponent<Image>();
        if (img != null)
        {
            img.enabled = true;
            img.color = Color.white;
            if (dn != null) img.sprite = dn;
        }

        var btn = arrow.GetComponent<Button>();
        if (btn == null) return;

        Transform self = transform;
        Image imgRef = img;
        Sprite dnRef = dn;
        Sprite rtRef = rt;
        btn.onClick.AddListener(() =>
        {
            bool on = !self.GetChild(1).gameObject.activeSelf;
            int vis = 1;
            for (int k = 1; k < self.childCount; k++)
            {
                self.GetChild(k).gameObject.SetActive(on);
                if (on) vis++;
            }
            if (imgRef != null)
            {
                Sprite s = on ? dnRef : rtRef;
                if (s != null) imgRef.sprite = s;
            }
            var crt = (RectTransform)self;
            crt.sizeDelta = new Vector2(crt.sizeDelta.x, __padTop + vis * __rowH);
        });
    }
}
