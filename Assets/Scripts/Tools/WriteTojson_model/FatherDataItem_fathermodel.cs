using System.Collections.Generic;

public class FatherDataItem_fathermodel
{
    /// <summary>
    /// 
    /// </summary>
    public string Name { get; set; }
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
 
public class Modeldata_father
{
    /// <summary>
    /// 
    /// </summary>
    public string FatherName { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public List <FatherDataItem_fathermodel> FatherData { get; set; }
}

