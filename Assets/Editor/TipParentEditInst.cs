using System.Collections;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
[CustomEditor(typeof(TipParentEdit))]
public class TipParentEditInst : Editor
{
    public override void OnInspectorGUI()
    {
        TipParentEdit item = (TipParentEdit)target;


        GUILayout.BeginHorizontal();

        if (GUILayout.Button("´´½¨2DTip"))
        {
            item.createTip2D();
        }

        GUILayout.EndHorizontal();


        DrawDefaultInspector();
    }
}
