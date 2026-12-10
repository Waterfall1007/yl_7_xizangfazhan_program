using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Modeldata
{
    /// <summary>
    /// 
    /// </summary>
    public string grandFatherName { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public List<FatherDataItem> FatherData { get; set; }
}
public class DataItem
{
    /// <summary>
    /// 
    /// </summary>
    public string son_name { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string x { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string y { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string z { get; set; }
}

public class FatherDataItem
{
    public string FatherName { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public List<DataItem> data { get; set; }
}

