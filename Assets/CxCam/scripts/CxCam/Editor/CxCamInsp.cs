using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
[CustomEditor(typeof(CxCamera))] //对UIWidget对象编辑窗进行的重构
public class CxCameraInsp : Editor
{
    public string cxCamID;

    public override void OnInspectorGUI()
    {
        CxCamera cam = (CxCamera)target;
        GUILayout.BeginHorizontal();
        GUILayout.Label("CxCamID:");
        cxCamID = GUILayout.TextField(cxCamID);
        GUILayout.EndHorizontal();

        GUILayout.BeginHorizontal();

        if (GUILayout.Button("保存当前状态"))
        {
            cam.addPoint(cxCamID);
        }
        if (GUILayout.Button("删除CameraID数据"))
        {
            cam.deletePoint(cxCamID);
        }

        if (GUILayout.Button("读取文件"))
        {
            cam.readFromFile();
        }
        if (GUILayout.Button("保存文件"))
        {
            cam.saveToFile();
        }
        GUILayout.EndHorizontal();

        GUILayout.BeginHorizontal();
        if (GUILayout.Button("飞到当前位置"))
        {
            if (!string.IsNullOrEmpty(cxCamID))
            {
                cam.flyPoint(cxCamID);
            }
        }

        GUILayout.EndHorizontal();
        DrawDefaultInspector();
    }



}
