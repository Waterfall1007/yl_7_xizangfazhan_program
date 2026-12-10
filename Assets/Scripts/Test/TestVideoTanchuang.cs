using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TestVideoTanchuang : MonoBehaviour
{
    public string videoID;
    void Start()
    {
       
    }
    private void Update()
    {
        if (Input.GetKeyDown(KeyCode.Space ))
        {
            FullScreenManager.Instance.Play(videoID);
        }
    }
}
