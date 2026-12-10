using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Person_ListData : MonoBehaviour
{
    public static Person_ListData Instance;
    private void Awake()
    {
        Instance = this;
    }
    
    private void Start()
    {
        GetData();
    }
    void GetData() {
        //≤‚ ‘ ˝æ›
     string sddad=   FileTool.Read(GameManager.TestJson);
        
    }
}
