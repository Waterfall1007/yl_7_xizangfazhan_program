using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class LoadSceneProgressBar : MonoBehaviour
{
    public Image progressImage;

    public GameObject icon;

    public Transform iconStartPos;
    public Transform iconEndPos;

    public Text progressNum;

    private float difference;

    public bool isLoadModel = false;
    public float modelProgress;
    public Text loadModelText;
    public bool isprogressNum;
    void Start()
    {
        difference = iconEndPos.transform.localPosition.x - iconStartPos.localPosition.x;
    }

    public void SetProgress(float progress)
    {
        progressImage.fillAmount = progress;

        progressNum.text = ((int)(progress * 100)) + "%";

        icon.transform.localPosition = new Vector3((difference * progress) + iconStartPos.transform.localPosition.x, icon.transform.localPosition.y, icon.transform.localPosition.z);
    }

    void Update()
    {
        if (isprogressNum)
        {
            progressNum.GetComponent<RectTransform>().anchoredPosition3D = new Vector3(icon.transform.localPosition.x, progressNum.transform.localPosition.y, progressNum.transform.localPosition.z);
        }
        if (isLoadModel)
        {
            SetProgress(modelProgress);
        }

    }

}
