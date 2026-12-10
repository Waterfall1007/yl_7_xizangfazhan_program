using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Env_kanban : MonoBehaviour
{
    private Button kanban_bt;
    public GameObject kanabn_panel;
    void Start()
    {
        kanban_bt = GetComponent<Button>();
        kanban_bt.onClick.AddListener(()=> {
            //生成一个看板
            kanabn_panel.SetActive(true);
        });
    }

   
}
