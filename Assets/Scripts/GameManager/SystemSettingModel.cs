using System;

[Serializable]
public class SystemSettingModel
{
    /// <summary>
    /// 音频音量 视频音量
    /// </summary>
    public double AudioVolume;
    public bool EnableAudioVolume;

    /// <summary>
    /// 鼠标旋转灵敏度
    /// </summary>
    public double MouseRotateSpeed;

    /// <summary>
    /// 鼠标拖拽灵敏度
    /// </summary>
    public double MouseDragSpeed;

    /// <summary>
    /// 鼠标缩放灵敏度
    /// </summary>
    public double MouseZoomSpeed;


    /// <summary>
    /// 动画
    /// </summary>
    public string animtion;

}
[Serializable]
public class ShowSettingModel {
    public bool shipin_model;//0隐藏1显示
    public bool renyuan_model;
    public bool huanjing_model;
    public bool Qingxie_model;
    public bool Dantihua_model;
    public bool Map_model;
    public bool Jinghang_model;
    public bool WaterMointer_model;//水质监测
}