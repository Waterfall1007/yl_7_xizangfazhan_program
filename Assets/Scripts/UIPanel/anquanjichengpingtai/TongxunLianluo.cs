using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class TongxunLianluo : MonoBehaviour
{
    //public GameObject item;
    //public Transform parent;

    public Text one_;
    public Text one;
    public Text two_;
    public Text two;
    public Text three_;
    public Text three;
    public Text four_;
    public Text four;
    void Start()
    {
        ReadData();
    }
    void ReadData()
    {
        string path = GameManager.JizhanInfo;
        string[] datas = FileTool.ReadCsv(path);

        // GameObject game=  Instantiate(item,parent);
        string[] dad = datas[0].Split(',');
        one_.text = dad[0];
        one.text = dad[1];
        string[] dads = datas[1].Split(',');
        two_.text = dads[0];
        two.text = dads[1];
        string[] dad3s = datas[2].Split(',');
        three_.text = dad3s[0];
        three.text = dad3s[1];
        string[] dad4s = datas[3].Split(',');
        four_.text = dad4s[0];
        four.text = dad4s[1];

    }

}
