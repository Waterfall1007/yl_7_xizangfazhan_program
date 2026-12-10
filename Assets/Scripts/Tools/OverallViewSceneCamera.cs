using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using DG.Tweening;
using UnityEngine.PlayerLoop;
using UnityEngine.UIElements;

/// <summary>
/// 全景相机
///
/// 控制相机的漫游
/// </summary>
public class OverallViewSceneCamera : MonoBehaviour
{
    private DOTweenPath overallTween;

    


    void Awake()
    {
        overallTween = GetComponent<DOTweenPath>();
    }


   
 

    public void StopRoaming()
    {
        overallTween.DOPause();

       
    }
}