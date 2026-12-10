using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using DG.Tweening;

public class StartConsole : MonoBehaviour
{
    public static StartConsole _instance;

    public Text myText;

    private void Awake()
    {

        if (_instance == null)
        {
            _instance = this;
        }
        else if (_instance != this)
        {
            Destroy(gameObject);
        }
    }

    public void print(string msg)
    {
        myText.text = "";
        myText.DOColor(Color.black, 1f);
        myText.DOText(msg,1f);
    }

    public void printError(string msg)
    {
        myText.text = "";
        myText.DOColor(Color.red,1f);
        myText.DOText(msg, 1f);
    }

}
