using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using DG.Tweening;
public class PanelBase : MonoBehaviour,UIInterface
{
    public DOTweenAnimation tweenAnimation_left;
    public DOTweenAnimation tweenAnimation_right;

    public void CallUIControler()
    {
       
    }

    public void Close(Action action)
    {
        tweenAnimation_left?.DOPlayBackwards();
        tweenAnimation_right?.DOPlayBackwards();

        action?.Invoke();
    }

    public void Show(Action action)
    {
        //动画啊之类的
        tweenAnimation_left?.DOPlayForward();
        tweenAnimation_right?.DOPlayForward();
        action?.Invoke();
    }

   public virtual void Start()
    {

    }


}
