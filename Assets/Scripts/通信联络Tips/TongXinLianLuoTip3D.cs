using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TongXinLianLuoTip3D : Tip3DRoot
{

    public string cameraPos;
    public string tipName;
    private void Start()
    {
        offset = new Vector3(0,70*Screen.height /2160.0f,0);

    }

    public override void onInit()
    {
        base.onInit();


    }
    public override void onClose()
    {
        base.onClose();


    }
    public override void onQuit()
    {
        base.onQuit();


    }



    void Update()
    {
        try
        {
            {

                tip2DObj.transform.position = new Vector3(Camera.main.WorldToScreenPoint(target.position).x + offset.x, Camera.main.WorldToScreenPoint(target.position).y + offset.y, 0);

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
