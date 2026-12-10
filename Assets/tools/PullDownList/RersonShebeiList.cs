using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class RersonShebeiList : SBList
{
    public override void Awake()
    {
        base.Awake();
    }

    private void OnEnable()
    {
        StartCoroutine(RefushLlist());
    }
    IEnumerator RefushLlist()
    {
        RefushListData();
        yield return null;
    }

    private void RefushListData()
    {
        
    }

    private void OnDisable()
    {
        StopCoroutine(RefushLlist());
        DestroyClose();
    }
}
