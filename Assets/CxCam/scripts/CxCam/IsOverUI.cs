using UnityEngine;
using System.Collections;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using System.Collections.Generic;
using System.Text;

public class IsOverUI : MonoBehaviour
{

    // Use this for initialization
    void Start()
    {
        instance = this;
    }

    public Canvas canvas;
    public Canvas canvas2;

    public static IsOverUI instance;

    public static int hovId;
    public bool IsPointerOverUIObject(Canvas _canvas, Canvas _canvas2, Vector2 _screenPosition)
    {
        if (OverUIObjects(_canvas, _screenPosition).Count > 0)
        {
            hovId = 0;
            return true;
        }
            
        if (_canvas2!=null &&OverUIObjects(_canvas2, _screenPosition).Count > 0)
        {
            hovId = 1;
            return true;
        }
        hovId = -1;
        return false;
    }
    public bool IsPointerOverUIObject(Canvas _canvas, Vector2 _screenPosition)
    {
        return OverUIObjects(_canvas, _screenPosition).Count > 0 ? true : false;
    }

    public static bool IsInputing
    {
        get
        {
            GameObject ga = EventSystem.current.currentSelectedGameObject;
            if (ga != null && ga.GetComponent<InputField>() != null)
            {
                return true;
            }
            return false;
        }
    }

    public static bool IsPointerOverUIObject(Vector2 _screenPosition)
    {
        return instance.OverUIObjects(instance.canvas, _screenPosition).Count > 0 ? true : false;
    }

    public List<RaycastResult> results;
    public List<RaycastResult> OverUIObjects(Canvas _canvas, Vector2 _screenPosition)
    {
        //实例化点击事件 
        PointerEventData eventDataCurrentPosition = new PointerEventData(EventSystem.current);
        //将点击位置的屏幕坐标赋值给点击事件 
        eventDataCurrentPosition.position = _screenPosition;
        //获取画布上的 GraphicRaycaster 组件 
        GraphicRaycaster uiRaycaster = _canvas.gameObject.GetComponent<GraphicRaycaster>();
        results = new List<RaycastResult>();
        // GraphicRaycaster 发射射线 
        uiRaycaster.Raycast(eventDataCurrentPosition, results);
        return results;
    }

    public int overMe(GameObject _t)
    {
        if (_t == null)
        {
            return -1;
        }
        if (results != null)
        {
            for (int i = 0; i < results.Count; i++)
            {
                if (results[i].gameObject == _t)
                {
                    return 1;
                }
            }
            return 0;
        }
        else
        {
            return -1;
        }
    }

    // Update is called once per frame
    public bool isOverUI;
    public static bool sIsOverUI;
    void Update()
    {
#if (UNITY_ANDROID || UNITY_IPHONE) && !UNITY_EDITOR
        if (Input.touchCount > 0) 
        {
            isOverUI = IsPointerOverUIObject(canvas, Input.GetTouch(0).position);
        }
#else
        isOverUI = IsPointerOverUIObject(canvas, canvas2, Input.mousePosition);//IsPointerOverUIObject(canvas, Input.mousePosition);
#endif
        sIsOverUI = isOverUI;
    }
    public bool debug = false;
    void OnGUI()
    {
        if (debug)
        {
            GUILayout.Label("is on ui: \r\n" + isOverUI);
            if (results != null)
            {
                StringBuilder sb = new StringBuilder();
                sb.AppendFormat("Point on {0} objects\r\n", results.Count);
                for (int i = 0; i < results.Count; i++)
                {
                    sb.AppendFormat("{0}  {1}\r\n", i + 1, results[i].gameObject != null ? results[i].gameObject.name : "NULL");
                }
                GUILayout.Label(sb.ToString());
            }
            else
            {
                GUILayout.Label(string.Format("resual is null"));
            }
        }
    }
}
