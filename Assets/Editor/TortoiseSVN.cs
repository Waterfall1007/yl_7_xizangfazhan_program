using System.Diagnostics;
using UnityEditor;
using UnityEngine;
#if UNITY_EDITOR_WIN
public static class TortoiseSVN 
{
    const string SVN_EXE = "TortoiseProc.exe";
    const string PATH_CMD_FMT = "/command:{0} /path:{1} /closeonend:0";
    const string UPDATE_CMD = "update";
    const string COMMIT_CMD = "commit";

    static string GetCurrentPath()
    {
        return AssetDatabase.GetAssetPath(Selection.activeObject);
    }

    static string GetRootPath()
    {
        return Application.dataPath;
    }

    [MenuItem("Assets/SVN/Update", false, 100)]
    public static void Update()
    {
        Process.Start(SVN_EXE, string.Format(PATH_CMD_FMT, UPDATE_CMD, GetCurrentPath()));
    }

    [MenuItem("Assets/SVN/Commit", false, 101)]
    public static void Commit()
    {
        Process.Start(SVN_EXE, string.Format(PATH_CMD_FMT, COMMIT_CMD, GetCurrentPath()));
    }

    [MenuItem("Assets/SVN/UpdateAll", false, 200)]
    public static void UpdateAll()
    {
        Process.Start(SVN_EXE, string.Format(PATH_CMD_FMT, UPDATE_CMD, GetRootPath()));
    }

    [MenuItem("Assets/SVN/CommitAll", false, 201)]
    public static void CommitAll()
    {
        Process.Start(SVN_EXE, string.Format(PATH_CMD_FMT, COMMIT_CMD, GetRootPath()));
    }
}
#endif
