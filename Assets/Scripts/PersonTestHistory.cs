using System.Collections.Generic;

public class DataItems
{
    /// <summary>
    /// 
    /// </summary>
    public string bussId { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string personId { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string dataId { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string gisX { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string gisY { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string gisZ { get; set; }
    /// <summary>
    /// Õı³£
    /// </summary>
    public string alarmState { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string leaveTime { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string dataTime { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public long longTime { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public object gpsTime { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public int isAble { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string createTime { get; set; }

}

public class Root
{
    /// <summary>
    /// 
    /// </summary>
    public int status { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public string message { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public List<DataItems> data { get; set; }
    /// <summary>
    /// 
    /// </summary>
    public bool ok { get; set; }
}