
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using Newtonsoft.Json;
public class WriteModelFatherJson : EditorWindow
{

    [MenuItem("Test/writeFatherJson")]
    public static void OpenWindow()
    {
        var w = EditorWindow.GetWindow(typeof(WriteModelFatherJson), false, "WriteModelFatherJson", true);
        //打开窗体实例
        w.Show();
    }

    private void OnGUI()
    {
        if (GUILayout.Button("转换Json"))
        {
            Modeldata_father modeldata_ = new Modeldata_father();
            //选中的物体下的所有子物体
            GameObject game = Selection.activeGameObject;
            modeldata_.FatherName = game.name;

            int count = game.transform.childCount;
            modeldata_.FatherData = new List<FatherDataItem_fathermodel>();
            for (int i = 0; i < count; i++)
            {
                FatherDataItem_fathermodel fatherDataItem_Fathermodel = new FatherDataItem_fathermodel();
                 Transform son_trn = game.transform.GetChild(i);
                fatherDataItem_Fathermodel.Name = son_trn.gameObject.name;
                fatherDataItem_Fathermodel.x = son_trn.position.x.ToString();
                fatherDataItem_Fathermodel.y = son_trn.position.y.ToString();
                fatherDataItem_Fathermodel.z = son_trn.position.z.ToString();
                modeldata_.FatherData.Add(fatherDataItem_Fathermodel);
            }
            string dadada = JsonConvert.SerializeObject(modeldata_);
            FileTool.Write(GameManager.JizhanModelPath, dadada);
            Debug.LogError(dadada);

        }
    }
}


