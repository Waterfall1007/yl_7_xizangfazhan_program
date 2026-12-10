using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UIElements;




[Serializable]
public class   FocusEvent : UnityEvent<Vector3,Vector3,float,CameraState>{}
/// <summary>
/// 相机聚焦(按钮使用)
/// </summary>
public class CameraFocus : MonoBehaviour
{
    [Header("相机目标坐标")]
    public Vector3 targetPosition;

    [Header("相机与目标的距离")]
    public float distance;

    [Header("相机x,y旋转 z为0")]
    public Vector3 rotation;

    
    
    [SerializeField]
    public FocusEvent focusEvent;
    [Header("相机身上记录的位置ID，兼容以前数据，如果有此ID，则使用此ID数据")]
    public string CxCameraID;

    /// <summary>
    /// 聚焦目标
    /// </summary>
  
        /// <summary>
        /// 聚焦目标
        /// </summary>
        public void FocusTarget()
        {
            if (focusEvent != null)
            {
                if (string.IsNullOrEmpty(CxCameraID))
                {
                    focusEvent.Invoke(rotation, targetPosition, distance, CameraState.FocuseTarget);
                }
                else
                {
                    CxCamera.instance.flyPoint(CxCameraID);
                }

            }

        }
}