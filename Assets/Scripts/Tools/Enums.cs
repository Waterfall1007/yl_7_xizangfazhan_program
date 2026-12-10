public enum kDeviceIdentifier
{
    /// <summary>
    /// 视频监控
    /// </summary>
    SB_VideoSurveillance,//
    /// <summary>
    /// 生产监控车
    /// </summary>
    SB_ProductionSurveillance,//
    /// <summary>
    /// 环境监测
    /// </summary>
    SB_EnvironmentSurveillance,//
    /// <summary>
    /// 边坡监测
    /// </summary>
    SB_SlopeSurveillance,//
    /// <summary>
    /// 周界报警
    /// </summary>
    SB_PerimeterSurveillance,//

    /// <summary>
    /// 人员定位
    /// </summary>
    SB_PersonSurveillance,//
    SB_PersonHistory,//
    /// <summary>
    /// 人员定位附件
    /// </summary>
    SB_PersonSurveillance1,//


    /// <summary>
    /// 雨量监测
    /// </summary>
    SB_RainfallSurveillance,//
    /// <summary>
    /// 裂缝监测
    /// </summary>
    SB_CrackSurveillance,//
    /// <summary>
    /// 地下设备
    /// </summary>
    SB_DeviceListDX,//
    SB_JizhanDX,
    SB_Model_NoPosition,
    SB_WaterMointer,//水质监测
    SB_JiFangDongShi,//机房 硐室
    special = 999

}
public enum SB_Online
{
    Online,// 在线,
    OffLine,//离线,
    special//null
}
public enum SB_State
{
    Mormal,// 正常,
    Police,// 报警
    special//null
}
public enum Safe_UITitleI
{
    SafePanel,//安全看板
    SafeVideo,//视频监控
    SafePerson,//人员定位
    SafeEnv,//环境监测
    SafeCall,//通讯联络
    WaterMoiter,//水质监测
}
/// <summary>
/// 生产管控
/// </summary>
public enum Pro_UITitleI
{
    Gongyiliuchengdonghua,
    Yuejiekaicai,
    Cheliangdiaodu,//
    Shengchancheliangjiankong,//
}