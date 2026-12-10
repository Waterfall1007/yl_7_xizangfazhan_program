using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class ChangePoint_List : MonoBehaviour
{
    public Button bt;
    private bool isactive;
    public GameObject gamel;

    public GameObject perfab;
    public Transform perafab_trans;


    public GameObject mo_point;
    public GameObject ui_point;
    public Transform ui_point_trans;
    private List<string> data_list = new List<string>() {
    "生活区","协力单位生活区","磨砂充填站","3890坑口",
        "值班室","仓库","3960平硐","35千伏变电房",
        "变电所","空压房","河沙充填站","炸药库",

    };


    private Dictionary<string, Vector3> data_points = new Dictionary<string, Vector3>() {
        { "生活区",new Vector3(0,0,0)}, { "协力单位生活区",new Vector3(0,0,0)},
         { "磨砂充填站",new Vector3(0,0,0)}, { "3890坑口",new Vector3(0,0,0)},
          { "值班室",new Vector3(0,0,0)}, { "仓库",new Vector3(0,0,0)},
          { "3960平硐",new Vector3(0,0,0)}, { "35千伏变电房",new Vector3(0,0,0)},
          { "变电所",new Vector3(0,0,0)}, { "空压房",new Vector3(0,0,0)},
           { "河沙充填站",new Vector3(0,0,0)}, { "炸药库",new Vector3(0,0,0)}
    };
    private void Awake()
    {
       StartCoroutine( InitDic());
    }
    void Start()
    {
        isactive = false;
        bt.onClick.AddListener(()=> {
            isactive = !isactive;
            if (!isactive)
            {
                gamel.SetActive(true);
            }
            else
            {
                gamel.SetActive(false);
            }
        });
      
    }
    IEnumerator InitDic() {
        MeshRenderer[] renderers= ModelManager.Instance.positions.transform.GetComponentsInChildren<MeshRenderer>();
        for (int i = 0; i < renderers.Length; i++)
        {
            if (data_points.ContainsKey(renderers[i].name))
            {
                data_points[renderers[i].name] = renderers[i].transform.position;
            }
        }

        GameObject mo_point_trans = new GameObject("PointsTrans_UICreate");
        mo_point_trans.transform.SetParent(ModelManager.Instance.CreateGame.transform);
        for (int i = 0; i < data_list.Count; i++)
        {
            GameObject game = Instantiate(perfab, perafab_trans);
            game.SetActive(true);
            ChaangePoint_iTEM chaangePoint_ITEM = game.GetComponent<ChaangePoint_iTEM>();
            chaangePoint_ITEM.name_.text = data_list[i];
        }

        foreach (var item in data_points)
        {
            GameObject mo_point_game = Instantiate(mo_point, mo_point_trans.transform);
            mo_point_game.transform.position = item.Value;
            GameObject ui_point_game = Instantiate(ui_point, ui_point_trans);
            ui_point_game.transform.GetChild(0).GetComponent<Text>().text = item.Key;
            mo_point_game.AddComponent<Pro>().blood = ui_point_game.GetComponent<Image>();
            mo_point_game.SetActive(true);

           // ui_point_game.SetActive(true);
        }
        yield return null;
    }
}
