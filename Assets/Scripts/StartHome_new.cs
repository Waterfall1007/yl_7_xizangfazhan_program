using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class StartHome_new : MonoBehaviour
{
    public Sprite b2;//Ñ¡ÖÐ×´Ì¬
    public Sprite b1;//Ä¬ÈÏ×´Ì¬
    public GameObject button;
    // Start is called before the first frame update


    private void Start()
    {
        StartGPSaaa(button, b2);
    }
    private void OnDestroy()
    {
        button.transform.GetComponent<ButtonManager_New>().isSelectedState = false;
        button.GetComponent<Image>().sprite = b1;
    }
    public void StartGPSaaa(GameObject game, Sprite b2)
    {
        StartCoroutine(DelayToInvoke.DelayToInvokeDo(() =>
        {
            button.transform.GetComponent<ButtonManager_New>().OnClick(button);
            button.GetComponent<Image>().sprite = b2;

        }, (0.2f)));
    }

}
