using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;


[Serializable]
public class   RomingEvent : UnityEvent<Vector3,Vector3,float,CameraState>{}

/// <summary>
/// 相机漫游(按钮使用)
/// </summary>
public class CameraRoming : MonoBehaviour
{
    [SerializeField]
    public FocusEvent focusEvent;

    public void OnClick()
    {
        if (focusEvent != null)
            focusEvent.Invoke( Vector3.zero, Vector3.zero, 0f,CameraState.Roming);
            
            
    }
}
