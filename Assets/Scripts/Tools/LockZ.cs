using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class LockZ : MonoBehaviour
{
    public bool isLock = true;

    // Update is called once per frame
    void LateUpdate()
    {
        if(isLock)
        {
            if (transform.localEulerAngles.z != 0)
            {
                float rotX = transform.localEulerAngles.x;
                float rotY = transform.localEulerAngles.y;
                transform.localEulerAngles = new Vector3(rotX, rotY, 0);
            }
        }
    }
}
