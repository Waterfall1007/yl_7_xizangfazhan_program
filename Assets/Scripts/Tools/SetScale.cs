using System.Collections;
using System.Collections.Generic;
using Unity.Collections;
using UnityEngine;
using UnityEngine.UI;

public class SetScale : MonoBehaviour
{


    public bool isHaveParentLay = false;

    public RectTransform VerticalLayoutGroup;



    public void PlayFroth()
    {


        StartCoroutine(PlayScaleAnimation(this.transform, 0, 1, 0.2f));


    }

    public void PlayBack()
    {
        StartCoroutine(PlayScaleAnimation(this.transform, 1, 0, 0.2f));
    }


    IEnumerator PlayScaleAnimation(Transform transform, float from, float to, float time)
    {

        float speed = (to - from) / time;

        float timeCount = 0f;

        while (timeCount < time)
        {
            float currValue = from + speed * timeCount;

            transform.localScale = new Vector3(transform.localScale.x
                , currValue, transform.localScale.z);

            if (isHaveParentLay)
            {
                if (VerticalLayoutGroup != null)
                    LayoutRebuilder.ForceRebuildLayoutImmediate(VerticalLayoutGroup);
                else
                {
                    Debug.LogError($" 未传入父级RectTransform");
                }
            }

            timeCount += Time.deltaTime;

            yield return 0;
        }
        transform.localScale = new Vector3(transform.localScale.x
            , to, transform.localScale.z);
        if (isHaveParentLay)
        {
            if (VerticalLayoutGroup != null)
                LayoutRebuilder.ForceRebuildLayoutImmediate(VerticalLayoutGroup);
            else
            {
                Debug.LogError($" 未传入父级RectTransform");
            }
        }

    }


    public void SetGridHeight(int num)
    {
        float childCount = rectTransform.childCount;//获得Layout Group子物体个数
        int k = (int)(childCount + num - 1) / num;
        float height = k * grid.cellSize.y;//行数乘以Cell的高度
        height += (k - 1) * grid.spacing.y;//每行之间有间隔
        height += grid.padding.top + grid.padding.bottom;//上下间隔
        rectTransform.SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, height);
    }
    public RectTransform rectTransform;
    public GridLayoutGroup grid;
}
