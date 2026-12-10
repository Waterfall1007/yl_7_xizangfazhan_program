using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Lingdang : MonoBehaviour
{
    public Text message;
    public Button message_bt;
    void Start()
    {
        message_bt.onClick.AddListener(()=>{ });
    }
    public void GetData() {
        //¼ÙÊý¾Ý
        int count = 121212;
        if (count>99)
        {
            message.text = "99+";
        }
        else
        {
            message.text = count.ToString();
        }
    
    }
}
