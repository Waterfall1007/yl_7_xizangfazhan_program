using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Tip3DRoot : MonoBehaviour
{
    public GameObject tip2DObj;
    public Vector3 offset = Vector3.zero;

    public Transform target;
    public virtual void onInit()
    {

    }
    public virtual void onQuit()
    {

    }


    public virtual void onClose()
    {

    }
    void Update()
    {
        try
        {
            if (tip2DObj != null)
            {
                tip2DObj.transform.position = new Vector3(Camera.main.WorldToScreenPoint(target.position).x + offset.x, Camera.main.WorldToScreenPoint(target.position).y + Screen.height / 1080.0f * offset.y, 0);
                if (isVisibleOn3dCamera(this.gameObject, Camera.main) && !tip2DObj.activeSelf)
                {
                    tip2DObj.SetActive(true);
                }
                if (!isVisibleOn3dCamera(this.gameObject, Camera.main) && tip2DObj.activeSelf)
                {
                    tip2DObj.SetActive(false);
                }
            }
        }
        catch (System.Exception)
        {
        }





    }

    /// <summary>
    /// 判断世界坐标系内的物体,摄像机是否可见
    /// </summary>
    /// <param name="obj"></param>
    /// <returns></returns>
    public bool isVisibleOn3dCamera(GameObject obj, Camera camera3d)
    {

        Vector3 pos = camera3d.WorldToViewportPoint(obj.transform.position);
        // Determine the visibility and the target alpha
        bool isVisible = (camera3d.orthographic || pos.z > 0f) && (pos.x > 0f && pos.x < 1f && pos.y > 0f && pos.y < 1f);
        if (Vector3.Distance(obj.transform.position, Camera.main.transform.position) > Camera.main.transform.GetChild(1).GetComponent<Camera>().farClipPlane)
        {
            isVisible = false;
        }
        return isVisible;
    }
}
