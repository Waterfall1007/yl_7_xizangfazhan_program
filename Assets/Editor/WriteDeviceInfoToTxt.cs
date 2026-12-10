using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using LitJson;

using UnityEditor;
using UnityEngine;


namespace TainHe.THEditor.DeviceTools
{
    public class WriteDeviceInfoToTxt : UnityEditor.Editor
    {
        /// <summary>
        /// 将选择的文件夹的里的预制件信息写入导文本中
        /// </summary>
        [MenuItem("Tool/WriteDeviceInfoToText")]
        public static void WriteDeviceInfo_InSelectedFolder_ToText()
        {
            //1 获取选中的unity文件夹 
            List<string> geUnityProjectSelectedPaths = GetUnityProjectSelectedPaths();

            List<DeviceModelInformation> deviceModelInformations = new List<DeviceModelInformation>();
            //2 找到文件夹里的fbx资源路径
            foreach (string path in geUnityProjectSelectedPaths)
            {
                List<FileInfo> findAllPrefabs = FindAllPrefabs(path + @"\");

                if (findAllPrefabs.Count == 0) Debug.LogError("请在Project面板里的streaming文件夹下选择有效文件夹");

                foreach (FileInfo info in findAllPrefabs)
                {
                    Debug.Log(info.FullName);
                    //1 设备相对路径
                    int index = GetSubStrCountInStr(info.FullName, @"Resources\", 0)[0];
                    string assetsPath =
                        info.FullName.Substring(index + @"Resources\".Length
                            , info.FullName.Length - index - @"Resources\".Length);
                    assetsPath = assetsPath.Split('.')[0];

                    //2 设备名
                    string fileNameWithoutExtension = Path.GetFileNameWithoutExtension(info.Name);
                    //3 设备类型
                    //DirectoryInfo di = new  DirectoryInfo(string.Format(@"{0}..\..\" , info.FullName));
                    DirectoryInfo di = new DirectoryInfo($@"{info.FullName}..\..\");

                    deviceModelInformations.Add(new DeviceModelInformation(fileNameWithoutExtension, di.Name,
                        @assetsPath));
                    Debug.Log($"{assetsPath}");
                }

                DeviceModelInfoList deviceModelInfoList = new DeviceModelInfoList(deviceModelInformations);


                string json = JsonMapper.ToJson(deviceModelInfoList);
                Debug.Log($"{json}");

                Regex reg = new Regex(@"(?i)\\[uU]([0-9a-f]{4})");
                json = reg.Replace(json
                    , delegate(Match m) { return ((char) Convert.ToInt32(m.Groups[1].Value, 16)).ToString(); });
                Debug.Log($"{json}");
                FileTools.SaveConfigFile(Global.DeviceInfosFile, json);
            }
        }


        /// <summary>
        /// 找到所有的预制件
        /// </summary>
        /// <param name="fullPath"></param>
        public static List<FileInfo> FindAllPrefabs(string fullPath)
        {
            List<FileInfo> result = new List<FileInfo>();

            //获取指定路径下面的所有资源文件  
            if (Directory.Exists(fullPath))
            {
                DirectoryInfo direction = new DirectoryInfo(fullPath);
                FileInfo[] files = direction.GetFiles("*", SearchOption.AllDirectories);


                for (int i = 0; i < files.Length; i++)
                {
                    if (files[i].Name.EndsWith(".prefab") == false) //如果文件不是以.fbx结尾跳出本次循环
                    {
                        continue;
                    }


                    result.Add(files[i]);
                }
            }

            return result;
        }


        /// <summary>
        /// 获取unity project面板中选中的文件夹
        /// </summary>
        /// <returns>选中的文件夹列表</returns>
        private static List<string> GetUnityProjectSelectedPaths()
        {
            List<string> unityPaths = new List<string>();

            //1 获取选中的unity文件夹  找到文件夹里的fbx资源路径
            string[] guids = Selection.assetGUIDs;


            int i = guids.Length;
            while (--i >= 0)
            {
                string guid = guids[i];
                string selectedAssetPath = AssetDatabase.GUIDToAssetPath(guid);

                unityPaths.Add(selectedAssetPath + @"\");
            }

            return unityPaths;
        }


        /// <summary>
        /// 获取子字符串在父字符串中的位置
        /// </summary>
        /// <param name="str">父字符串</param>
        /// <param name="substr">子字符串</param>
        /// <param name="StartPos">开始检索的位置</param>
        /// <returns>返回子字符串头的位置数组</returns>
        public static int[] GetSubStrCountInStr(string str, string substr, int StartPos)
        {
            int foundPos = -1;
            int count = 0;
            List<int> foundItems = new List<int>();

            do
            {
                foundPos = str.IndexOf(substr, StartPos);
                if (foundPos > -1)
                {
                    StartPos = foundPos + 1;
                    count++;
                    foundItems.Add(foundPos);
                }
            } while (foundPos > -1 && StartPos < str.Length);

            return ((int[]) foundItems.ToArray());
        }
    }
}