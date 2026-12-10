
using System.Collections.Generic;

/// <summary>
/// 设备模型信息
/// </summary>
public class DeviceModelInformation
{

    /// <summary>
    /// 设备名字
    /// </summary>
    public string deviceName;

    public string DeviceName
    {
        get => deviceName;
    }


    /// <summary>
    /// 设备型号
    /// </summary>
    public string deviceType;
    public string DeviceType
    {
        get => deviceType;
    }

    /// <summary>
    /// 设备路径
    /// </summary>
    public string devicePath;


    public DeviceModelInformation()
    {

    }

    public DeviceModelInformation(string name, string type, string path)
    {
        this.deviceName = name;
        this.deviceType = type;
        this.devicePath = path;
    }
}

/// <summary>
/// 设备信息列表
/// 数据类
/// </summary>
public class DeviceModelInfoList
{
    public List<DeviceModelInformation> deviceModelInformations;

    public DeviceModelInfoList()
    {
        deviceModelInformations = new List<DeviceModelInformation>();
    }

    public DeviceModelInfoList(List<DeviceModelInformation> deviceModelInformations)
    {
        this.deviceModelInformations = deviceModelInformations;
    }

}