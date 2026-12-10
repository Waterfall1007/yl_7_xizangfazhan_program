using DG.Tweening;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

public class StartHome : MonoBehaviour
{
    public Sprite b2;//选中状态
    public Sprite b1;//默认状态
    public GameObject button;
    // Start is called before the first frame update

   
    private void Start()
    {
        StartGPSaaa(button, b2);
    }
    private void OnDestroy()
    {
        button.transform.GetComponent<ButtonManager>().isSelectedState = false;
        button.GetComponent<Image>().sprite = b1;
    }
    public void StartGPSaaa(GameObject game,Sprite b2)
    {
        StartCoroutine(DelayToInvoke.DelayToInvokeDo(() =>
        {
            button.transform.GetComponent<ButtonManager>().OnClick(button);
            button.GetComponent<Image>().sprite = b2;

        }, (0.2f)));
    }
}
public class DelayToInvoke : MonoBehaviour//类似BLOCK函数
    {

        public static IEnumerator DelayToInvokeDo(Action action, float delaySeconds)
        {
            yield return new WaitForSeconds(delaySeconds);
            action();
        }
    } 