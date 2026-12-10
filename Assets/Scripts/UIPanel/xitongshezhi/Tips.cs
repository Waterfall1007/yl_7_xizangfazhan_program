using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Tips : MonoBehaviour
{
    public Text title_txt;
    public Button queding_bt;
    public Button quxiao_bt;

    private System.Action CALL;
    void Start()
    {
        quxiao_bt.onClick.AddListener(()=> {

            Destroy(gameObject);
        });
        queding_bt.onClick.AddListener(()=> {
            if (CALL==null)
            {
                Destroy(gameObject);
            }
            else
            {
                CALL.Invoke();
            }
            
        });
    }

    public void ShowTip(string msg,System.Action callback)
    {
        title_txt.text = msg;
        CALL = callback;
    }
        
    
}
