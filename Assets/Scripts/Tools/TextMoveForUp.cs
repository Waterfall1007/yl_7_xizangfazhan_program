using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.UI;

public class TextMoveForUp : MonoBehaviour
{

    /* 当前时间,用来在Update中固定时间移动字体的,不然移动速度无法控制 */
    private float CurrentTime;

    /* 判断当前字体是否移动 */
    private bool IsMove = false;

    /* 字体移动速度 */
    public float FontMoveSpeed = 5;

    private void Awake()
    {
        /* 为了让故事背景字体从下往上播放,不然是从中间开始播放的 */
        this.transform.localPosition = new Vector3(0, -1700, 0);
    }


    private void FixedUpdate()
    {
        FontMoveUp();
    }
    private void FontMoveUp()
    {

        CurrentTime = Time.fixedDeltaTime;
        /* 限制每0.2秒移动一次 */
       // if (CurrentTime >= 0.2f)
       // {
            float y = this.transform.localPosition.y;
            this.transform.localPosition = new Vector3(0, y + FontMoveSpeed* CurrentTime, 0);
           // IsMove = true;
            /* 循环播放,让字体从显示框上方消失后,在显示框下方再出现,如此循环*/
            if (y >= 1750)
            {
                this.transform.localPosition = new Vector3(0, -1700, 0);
            }
       // }

        if (IsMove == true)
        {
            CurrentTime = 0;
            IsMove = false;
        }

    }
}