using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class Env_TanchuangType_Item : MonoBehaviour
{
    public Text name_;
    public Text data_;
    public Image type_image;

    public Sprite[] sprites;
    public void GetData(deviceId_map_Class deviceId_map_Class) {

        name_.text = deviceId_map_Class.monitorType;
        data_.text = deviceId_map_Class.monitorData + " " + deviceId_map_Class.monitorUnit;
        if (deviceId_map_Class.monitorType=="·çËÙ")
        {
            type_image.sprite = sprites[0];
        }
        else 
        {
            type_image.sprite = sprites[1];
        }
    }

}
