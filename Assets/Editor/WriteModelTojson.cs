using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using Newtonsoft.Json;
public class WriteModelTojson : EditorWindow
{

    private GameObject[] games;
    [MenuItem("Test/writeSonJson")]
    public static void OpenWindow() {

        var w = EditorWindow.GetWindow(typeof(WriteModelTojson), false, "WriteModelTojson", true);
        //打开窗体实例
        w.Show();
    }
    string info;
    private void OnGUI()
    {
        info = GUILayout.TextArea(info, GUILayout.Width(500), GUILayout.Height(50));
        if (GUILayout.Button("转换Json"))
        {
            Modeldata modeldata = new Modeldata();
            //选中的物体下的所有子物体
            GameObject game=  Selection.activeGameObject;
            modeldata.grandFatherName = game.name;
            modeldata.FatherData = new List<FatherDataItem>();

            int count=  game.transform.childCount;
           
            for (int i = 0; i < count; i++)
            {
                FatherDataItem fatherDataItem = new FatherDataItem();
                Transform son_trn=  game.transform.GetChild(i);
                fatherDataItem.FatherName = son_trn.name;

                fatherDataItem.data = new List<DataItem>();
                modeldata.FatherData.Add(fatherDataItem);

                Transform[] sons_trans= son_trn.GetComponentsInChildren<Transform>();
                for (int q = 1; q < sons_trans.Length; q++)
                {
                    DataItem data = new DataItem();

                    data.son_name = sons_trans[q].name;

                    data.x = sons_trans[q].transform.position.x.ToString("0.0000");
                    data.y = sons_trans[q].transform.position.y.ToString("0.0000");
                    data.z = sons_trans[q].transform.position.z.ToString("0.0000");


                    fatherDataItem.data.Add(data);
                }
            }
         string dadada=  JsonConvert.SerializeObject(modeldata);
            string str = Application.streamingAssetsPath + "/";
            FileTool.Write(str+info+".json", dadada);
            Debug.LogError(dadada);

        }
    }
}


