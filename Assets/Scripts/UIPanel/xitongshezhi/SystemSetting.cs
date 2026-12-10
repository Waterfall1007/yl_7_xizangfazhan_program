using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class SystemSetting : MonoBehaviour
{
    public GameObject start_bt;
    public Button close_bt;
    public Button quit_bt;
    private void Start()
    {

        start_bt.transform.GetComponent<ButtonManager_New>().OnClick(start_bt);
        close_bt.onClick.AddListener(Close);
        quit_bt.onClick.AddListener(QuitCall);
    }

    private void QuitCall()
    {
        TipsManager.Instance.ShowTips("是否要退出系统？",TipType.Action, Quit);
    }

    public void Close() {

        Destroy(this.gameObject);
    }
    public void Quit()
    {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#else
        Application.Quit();
#endif
    }
}
