using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class ShowHideManager : MonoBehaviour
{
    public static ShowHideManager Instance;
    private Button showgame_bt;
    private bool isshow = false;
    private bool isshipin = false;
    private bool isrenyuan = false;
    private bool ishuanjing = false;
    private bool isWaterMointer = false;

    public GameObject showGame;

    public Sprite xianshi_img;
    public Sprite yincang_img;

    public Sprite xianshi_img_dibiao;
    public Sprite yincang_img_dibiao;


    public Button shipin_bt;
    public Button renyuan_bt;
    public Button huanjingn_bt;

    public Button qingxie_bt;
    public Button dantihua_bt;
    public Button map_bt;
    public Button jianghang_bt;

    private bool isqingxie = false;
    private bool isdantihua = false;
    private bool ismap = false;
    private bool isjinghang = false;
    public void Awake()
    {
        Instance = this;
    }
    public ShowSettingModel showSettingModel;
    private void Start()
    {
        showgame_bt =transform.GetChild(0).  GetComponent<Button>();
        showgame_bt.onClick.AddListener(()=> {
            isshow = !isshow;
            if (isshow) showGame.SetActive(true);
            else showGame.SetActive(false);
           
        });
        showSettingModel = StartGame.Instance.ReadShowSetting();
        //showSettingModel.huanjing_model = true;
        //StartGame.Instance.WriteShowSetting(showSettingModel);
        Initjiankongdianwei();
    }
    void Initjiankongdianwei() {

        //读取显示设置
       // ShowSettingModel showSettingModel = new ShowSettingModel();
        
       

        //监控等实际物体并不显隐  后续加上goto
      
        ShowJiankong(showSettingModel);
      
        ShowORHide_dibiao(qingxie_bt,Model_Type.倾斜, showSettingModel.Qingxie_model);
        ShowORHide_dibiao(dantihua_bt, Model_Type.单体化, showSettingModel.Dantihua_model);
        ShowORHide_dibiao(map_bt, Model_Type.卫星, showSettingModel.Map_model);
        ShowORHide_dibiao(jianghang_bt, Model_Type.井巷, showSettingModel.Jinghang_model);

       
        shipin_bt.onClick.AddListener(()=> {
            isshipin = !isshipin;
            ShowORHide(shipin_bt, DataManager.Instance.DevicesList[kDeviceIdentifier.SB_VideoSurveillance], isshipin);
            showSettingModel.shipin_model = isshipin;

            StartGame.Instance.WriteShowSetting(showSettingModel);
        });
        renyuan_bt.onClick.AddListener(() =>
        {
            isrenyuan = !isrenyuan;
            ShowORHide(renyuan_bt, DataManager.Instance.DevicesList[kDeviceIdentifier.SB_PersonSurveillance], isrenyuan);
            showSettingModel.renyuan_model = isrenyuan;
            StartGame.Instance.WriteShowSetting(showSettingModel);
        });
        huanjingn_bt.onClick.AddListener(() =>
        {
            ishuanjing = !ishuanjing;
            ShowORHide(huanjingn_bt, DataManager.Instance.DevicesList[kDeviceIdentifier.SB_EnvironmentSurveillance], ishuanjing);
            showSettingModel.huanjing_model = ishuanjing;
            StartGame.Instance.WriteShowSetting(showSettingModel);
        });
        qingxie_bt.onClick.AddListener(()=> {
            isqingxie = !isqingxie;
            ShowORHide_dibiao(qingxie_bt,Model_Type.倾斜,isqingxie);
             //倾斜模型显示;
            showSettingModel.Qingxie_model = isqingxie;
           
            StartGame.Instance.WriteShowSetting(showSettingModel);
        });
        dantihua_bt.onClick.AddListener(() =>
        {
            isdantihua = !isdantihua;
            ShowORHide_dibiao(dantihua_bt, Model_Type.单体化, isdantihua);
            showSettingModel.Dantihua_model = isdantihua;
            StartGame.Instance.WriteShowSetting(showSettingModel);
        }); map_bt.onClick.AddListener(() =>
        {
            ismap = !ismap;
            ShowORHide_dibiao(map_bt, Model_Type.卫星, ismap);
            showSettingModel.Map_model = ismap;
            StartGame.Instance.WriteShowSetting(showSettingModel);
        }); jianghang_bt.onClick.AddListener(() =>
        {
            isjinghang = !isjinghang;
            ShowORHide_dibiao(jianghang_bt, Model_Type.井巷, isjinghang);
            showSettingModel.Jinghang_model = isjinghang;
            StartGame.Instance.WriteShowSetting(showSettingModel);
        });

    }
    void ShowJiankong(ShowSettingModel showSettingModel) {
        
        ShowORHide(shipin_bt,null, showSettingModel.shipin_model);
        ShowORHide(renyuan_bt, null, showSettingModel.renyuan_model);
        ShowORHide(huanjingn_bt, null, showSettingModel.huanjing_model);

    }
    void ShowORHide(Button button,Dictionary<string,GameObject> sactiveUI,bool isactive) {
        if (isactive)
        {
            button.GetComponent<Image>().sprite = xianshi_img;
            if (sactiveUI!=null)
            {
                foreach (var item in sactiveUI)
                {
                    if (item.Value.GetComponent<Bubble>().DataSet.GetValue("status").ToString()=="1")
                    {
                        item.Value.transform.SetParent(UIControler.Instance.DisplaysDevices());
                    }
                }
            }
           
        }
        else
        {

            button.GetComponent<Image>().sprite = yincang_img;
            if (sactiveUI!=null)
            {
                foreach (var item in sactiveUI)
                {
                    item.Value.transform.SetParent(UIControler.Instance.HiddenDevices());
                }
            }
           
        }
    }
    void ShowORHide_dibiao(Button button,Model_Type model_Type ,bool isactive)
    {
        if (isactive)
        {
            button.GetComponent<Image>().sprite = xianshi_img_dibiao;
        }
        else
        {
            button.GetComponent<Image>().sprite = yincang_img_dibiao;
        }
        ModelController.Instance.ShowModel(model_Type, isactive);
    }
}
