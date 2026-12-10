using System;
using System.Collections.Generic;
using UnityEngine;

public class BindableProperty<T>
{
    private List<Action> changelist = new List<Action>();
    private T _data;
    public BindableProperty(T data)
    {
        _data = data;
    }
    public T data
    {
        get { return _data; }
        set
        {
            _data = value;
            DispatchAll();
        }
    }
    public void AddListener(Action ac)
    {
        if (!changelist.Contains(ac))
        {
            changelist.Add(ac);
        }
        else
        {
            // Debug.LogWarning("重复监听");
        }
    }
    public void RemoveListener(Action ac)
    {
        if (changelist.Contains(ac))
        {
            changelist.Remove(ac);
        }
        else
        {
            //  Debug.LogWarning("移除的消息不存在");
        }
    }

    public void ClearListenr()
    {
        changelist.Clear();
        // Debug.LogWarning("清理成功");
    }
    private void DispatchAll()
    {
        foreach (var item in changelist)
        {
            item.Invoke();
        }
    }
}
