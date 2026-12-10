using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
using DG.Tweening;
using System;

public class JinghangList : SBList
{
    public Transform HiddenEquipment;
    public string rootName = "井巷列表";
    public override void Awake()
    {
        base.Awake();
    }
    private string model_paeh = GameManager.ModelPath;
    public void Start()
    {
        zanwushuju.SetActive(false);
        Init(rootName);
        string data= FileTool.Read(model_paeh);

        //  Modeldata modeldata= (Modeldata)JsonConvert.DeserializeObject(data);
      JObject model_info= JToken.Parse(data) as JObject;
      string  FatherName= model_info.GetValue("FatherName").ToString();
      Transform grandFatherName_trans= ModelManager.Instance.ModelPath_hangdao.transform.Find(FatherName);
      JArray FatherData = model_info.GetValue("FatherData") as JArray;
      for (int i = 0; i < FatherData.Count; i++)
      {
            JObject itemdata = FatherData[i] as JObject;
            string fathername=  itemdata.GetValue("Name").ToString();

            Transform fatherTrans=   grandFatherName_trans.Find(fathername);
            GameObject game=  Init(0, fathername);
            // model_trans_dic.Add(fathername, fatherTrans);
            // game.transform.GetChild(0).GetComponent<Button>().onClick.AddListener(()=>AddlistenerBt(fathername));
            game.GetComponent<ItemPanel>().game_sctive = fatherTrans.gameObject;
      }
    }

    private void AddlistenerBt(string fathername)
    {
        
       // if (model_trans_dic.ContainsKey(fathername))
       // {
       //    
       //       Transform trans=  model_trans_dic[fathername];
       //         //调用摄像机的定位
       //         Camera.main.GetComponent<FollowTrackingCamera3>().ChangeState(new Vector3(40,0,0),trans.position,50f,CameraState.FocuseTarget);
       //     
       // }
        
    }
    private bool __open = true;
    private bool __arrowFixed;

    void LateUpdate()
    {
        if (__arrowFixed) return;
        if (transform.childCount == 0) return;
        __arrowFixed = true;

        // only nodes that really have children keep the expand arrow
        var all = GetComponentsInChildren<ItemPanelBase>(true);
        for (int i = 0; i < all.Length; i++)
        {
            var ip = all[i];
            if (ip == null) continue;
            bool hasChild = false;
            for (int k = 0; k < ip.transform.childCount; k++)
            {
                if (ip.transform.GetChild(k).GetComponent<ItemPanelBase>() != null) { hasChild = true; break; }
            }
            if (hasChild) continue;
            var ab = ip.transform.Find("ContentPanel/ArrowButton");
            if (ab != null) ab.gameObject.SetActive(false);
            var tx = ip.transform.Find("ContentPanel/Text") as RectTransform;
            if (tx != null) tx.anchoredPosition = new Vector2(tx.anchoredPosition.x - 13.87f, tx.anchoredPosition.y);
        }

        // rotate the chevron when expanding / collapsing
        var rootIp = transform.GetChild(0);
        var rArrow = rootIp.Find("ContentPanel/ArrowButton");
        var rChev = rArrow != null ? rArrow.Find("chevron") : null;
        var rBtn = rArrow != null ? rArrow.GetComponent<Button>() : null;
        if (rChev != null && rBtn != null)
        {
            Transform cv = rChev;
            rBtn.onClick.AddListener(() =>
            {
                __open = !__open;
                cv.DOLocalRotate(new Vector3(0f, 0f, __open ? 0f : -90f), 0.25f);
            });
        }
    }
}
