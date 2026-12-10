using System.Text;
using UnityEditor;
using UnityEngine;

/// <summary>
/// 巷道模型对位辅助工具（只读测量 + 一键摆放）
/// 用途：把新导入的「巷道模型 全_场景坐标.fbx」放进场景，肉眼看是否和现有巷道对得上。
/// 不需要时直接删掉本文件即可，不影响工程其它部分。
/// </summary>
public static class TunnelAlignTool
{
    const string ModelPath = "Assets/西藏模型/巷道模型 全_场景坐标.fbx";
    const string ModelName = "巷道模型 全_场景坐标";

    // ---------------- 菜单 ----------------

    [MenuItem("Tools/巷道对齐/① 放入新模型并自动对准视角 %#t", false, 1)]
    public static void PlaceAtOrigin()
    {
        Place(Vector3.zero);
    }

    [MenuItem("Tools/巷道对齐/② 放入新模型 + 挪到现有巷道位置（直接看贴合）", false, 2)]
    public static void PlaceAndAlign()
    {
        Bounds oldB, newB;
        int oldCount;
        if (!CollectExisting(out oldB, out oldCount))
        {
            Debug.LogWarning("[巷道对齐] 场景里没找到现有巷道对象（名字以 SM_Tunnel 开头或以 _D 结尾）。");
            return;
        }
        GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        if (prefab == null) { Debug.LogError("[巷道对齐] 找不到模型：" + ModelPath); return; }

        newB = BoundsOf(prefab);
        Place(oldB.center - newB.center);
        Report(oldB, newB, oldCount, "(已挪到现有巷道包围盒中心)");
    }

    [MenuItem("Tools/巷道对齐/③ 测量：现有巷道 vs 新模型（只打印，不改场景）", false, 3)]
    public static void Measure()
    {
        Bounds oldB, newB;
        int oldCount;
        if (!CollectExisting(out oldB, out oldCount))
        {
            Debug.LogWarning("[巷道对齐] 场景里没找到现有巷道对象（名字以 SM_Tunnel 开头或以 _D 结尾）。");
            return;
        }
        GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        if (prefab == null) { Debug.LogError("[巷道对齐] 找不到模型：" + ModelPath); return; }
        newB = BoundsOf(prefab);
        Report(oldB, newB, oldCount, "");
    }

    [MenuItem("Tools/巷道对齐/④ 删掉场景里放进去的新模型", false, 4)]
    public static void RemovePlaced()
    {
        int n = 0;
        foreach (GameObject g in Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            if (g.name != ModelName) continue;
            Undo.DestroyObjectImmediate(g);
            n++;
        }
        Debug.Log("[巷道对齐] 已删除 " + n + " 个新模型实例。");
    }

    // ---------------- 实现 ----------------

    static void Place(Vector3 pos)
    {
        GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        if (prefab == null) { Debug.LogError("[巷道对齐] 找不到模型：" + ModelPath); return; }

        foreach (GameObject g in Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            if (g.name != ModelName) continue;
            Debug.LogWarning("[巷道对齐] 场景里已经有这个模型了：" + g.name + "（要重新放先点 ④ 删掉，或直接拖动它）");
            Selection.activeGameObject = g;
            if (SceneView.lastActiveSceneView != null) SceneView.lastActiveSceneView.FrameSelected();
            return;
        }

        GameObject go = PrefabUtility.InstantiatePrefab(prefab) as GameObject;
        if (go == null) { Debug.LogError("[巷道对齐] 实例化失败。"); return; }
        Undo.RegisterCreatedObjectUndo(go, "放入巷道模型");
        go.transform.position = pos;
        go.name = ModelName;
        Selection.activeGameObject = go;

        Bounds b = BoundsOf(go);
        Debug.Log("[巷道对齐] 已放入场景：" + go.name + "\n  位置 " + V(go.transform.position) +
                  "\n  模型实际占据的范围  中心 " + V(b.center) + "   尺寸 " + V(b.size) +
                  "\n  （按 Ctrl+Z 可撤销；在看不清时把鼠标移到 Scene 视图按 F 可重新聚焦）");

        if (SceneView.lastActiveSceneView != null) SceneView.lastActiveSceneView.FrameSelected();
        EditorGUIUtility.PingObject(go);
    }

    static void Report(Bounds oldB, Bounds newB, int oldCount, string tag)
    {
        var sb = new StringBuilder();
        sb.AppendLine("========== 巷道 vs 新模型 " + tag + " ==========");
        sb.AppendLine("现有巷道（" + oldCount + " 个渲染器）  中心 " + V(oldB.center) + "   尺寸 " + V(oldB.size));
        sb.AppendLine("新模型                          中心 " + V(newB.center) + "   尺寸 " + V(newB.size));
        sb.AppendLine("中心差 " + V(oldB.center - newB.center));
        sb.AppendLine("尺寸比 新/旧 = " + R(newB.size.x, oldB.size.x) + " , " + R(newB.size.y, oldB.size.y) + " , " + R(newB.size.z, oldB.size.z));
        sb.AppendLine("提示：三个尺寸比都接近 1.00 说明很可能是同一套几何；差很多说明模型本身不是同一个东西。");
        Debug.Log(sb.ToString());
    }

    /// <summary>场景里所有“现有巷道”渲染器的总包围盒。</summary>
    static bool CollectExisting(out Bounds total, out int count)
    {
        total = new Bounds();
        count = 0;
        bool has = false;
        foreach (Renderer r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
        {
            if (!IsOldTunnel(r.gameObject.name)) continue;
            if (!has) { total = r.bounds; has = true; }
            else total.Encapsulate(r.bounds);
            count++;
        }
        return has;
    }

    static bool IsOldTunnel(string n)
    {
        if (string.IsNullOrEmpty(n)) return false;
        if (n.Contains(ModelName)) return false;              // 排除新模型自己
        if (n.StartsWith("SM_Tunnel")) return true;           // 巷道壁/分段
        if (n.EndsWith("_D")) return true;                    // 巷道地面 *_D
        if (n == "3960" || n == "3970" || n == "4030") return true;
        return false;
    }

    /// <summary>拿物体（或未实例化的预制体）的总包围盒。</summary>
    static Bounds BoundsOf(GameObject root)
    {
        Bounds b = new Bounds();
        bool has = false;

        // 已实例化：优先用渲染器自带的世界包围盒
        if (root.scene.IsValid())
        {
            foreach (Renderer r in root.GetComponentsInChildren<Renderer>(true))
            {
                if (!has) { b = r.bounds; has = true; }
                else b.Encapsulate(r.bounds);
            }
            if (has) return b;
        }

        // 预制体资源 / 兜底：用网格包围盒手工算
        foreach (MeshFilter mf in root.GetComponentsInChildren<MeshFilter>(true))
        {
            Mesh m = mf.sharedMesh;
            if (m == null) continue;
            Bounds lb = m.bounds;
            Matrix4x4 mat = mf.transform.localToWorldMatrix;
            for (int i = 0; i < 8; i++)
            {
                Vector3 c = new Vector3(
                    (i & 1) == 0 ? lb.min.x : lb.max.x,
                    (i & 2) == 0 ? lb.min.y : lb.max.y,
                    (i & 4) == 0 ? lb.min.z : lb.max.z);
                Vector3 p = mat.MultiplyPoint3x4(c);
                if (!has) { b = new Bounds(p, Vector3.zero); has = true; }
                else b.Encapsulate(p);
            }
        }
        return b;
    }

    static string V(Vector3 v)
    {
        return "(" + v.x.ToString("0.0") + ", " + v.y.ToString("0.0") + ", " + v.z.ToString("0.0") + ")";
    }

    static string R(float a, float b) { return b == 0f ? "n/a" : (a / b).ToString("0.00"); }
}
