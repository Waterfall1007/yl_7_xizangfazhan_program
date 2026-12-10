using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class DrawLine : MonoBehaviour
{
    public static DrawLine Instance;
    LineRenderer lineRenderer;
    private void Awake()
    {
        Instance = this;
    }
    private void Start()
    {
        lineRenderer = GetComponent<LineRenderer>();
    }
    public void DrawAPolyline(List<DateVector3> dates) {

        lineRenderer.positionCount = dates.Count;
        lineRenderer.startWidth = 0.3f;
        lineRenderer.endWidth = 0.3f;
        Debug.Log($"画线数量{dates.Count}");
        for (int i = 0; i < dates.Count; i++)
        {
            //Debug.Log($"正在画第{i}条,{vector3s[i]}");
            lineRenderer.SetPosition(i, dates[i].vector3);
        }
    }
    public void ClearLine() {

        lineRenderer.positionCount = 0;
        //lineRenderer.
    }
}

