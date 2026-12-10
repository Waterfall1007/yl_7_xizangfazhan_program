using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class ZHInanzhen : MonoBehaviour
{
    private float zRotation;
    private Image rotate;
    void Start()
    {
        rotate = transform.Find("rotate").GetComponent<Image>();
    }

    // Update is called once per frame
    void Update()
    {
        zRotation = Camera.main.transform.eulerAngles.y;  //player是unity第一人称

        rotate.transform.eulerAngles = new Vector3(0, 0,180+ zRotation);　　//改变image的Z轴rotatio
    }
}
