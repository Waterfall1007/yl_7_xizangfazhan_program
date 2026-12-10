using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Pro : MonoBehaviour
{
    public Image blood;
    public CamType camType = CamType.Main;
    public Camera camera_two;
    public float distance=300f;
    private void Start()
    {
        // DestroyObj(_gameManager.OBJ.transform.parent.gameObject,1);
        // instinto();


    }

    void Update()
    {
       
            if (blood.transform.parent.gameObject.activeSelf)
            {
                blood.fillAmount -= Time.deltaTime / 50.0f;
            if (camType==CamType.Main)
            {
                blood.gameObject.transform.position = new Vector3(Camera.main.WorldToScreenPoint(transform.position).x, Camera.main.WorldToScreenPoint(transform.position).y + 40, 0);

                if (isVisibleOn3dCamera(this.gameObject, Camera.main) && !blood.gameObject.activeSelf)
                {
                    blood.gameObject.SetActive(true);

                }
                if (!isVisibleOn3dCamera(this.gameObject, Camera.main) && blood.gameObject.activeSelf)
                {
                    blood.gameObject.SetActive(false);
                }
            }
            else
            {
                blood.gameObject.transform.position = new Vector3(camera_two.WorldToScreenPoint(transform.position).x, (camera_two.WorldToScreenPoint(transform.position).y )+ 40, 0);


                /*blood.gameObject.transform.position*/
                if (isVisibleOn3dCamera(this.gameObject, camera_two) && !blood.gameObject.activeSelf)
                {
                    blood.gameObject.SetActive(true);

                }
                if (!isVisibleOn3dCamera(this.gameObject, camera_two) && blood.gameObject.activeSelf)
                {
                    blood.gameObject.SetActive(false);
                }
            }

                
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
        bool isVisible = (camera3d.orthographic || pos.z > 0f) && (pos.x > 0f && pos.x < 1f && pos.y > 0f && pos.y < 0.9f);
        if (CamType.Main==camType)
        {
            if (Vector3.Distance(obj.transform.position, Camera.main.transform.position) > /*Camera.main.farClipPlane*/distance)
            {
                isVisible = false;
            }
        }
        else
        {
            if (Vector3.Distance(obj.transform.position, camera_two.transform.position) > camera_two.farClipPlane)
            {
                isVisible = false;
            }
        }
       
        return isVisible;
    }

    /// <summary>
    ///判断世界坐标系内的一个点,摄像机是否可见
    /// </summary>
    /// <param name="obj"></param>
    /// <returns></returns>
    public bool isVisibleOn3dCamera(Vector3 pos, Camera camera3d)
    {
        pos = camera3d.WorldToViewportPoint(pos);
        bool isVisible = (camera3d.orthographic || pos.z > 0f) && (pos.x > 0f && pos.x < 1f && pos.y > 0f && pos.y < 1f);
        return isVisible;
    }
}
public enum CamType { 
Main,
Two
}