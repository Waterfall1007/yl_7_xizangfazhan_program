using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
public class UIEnter_Exit : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
{
    public void OnPointerEnter(PointerEventData eventData)
    {
        Camera.main.GetComponent<FollowTrackingCamera3>().enableZoom = false;
    }

    public void OnPointerExit(PointerEventData eventData)
    {
        Camera.main.GetComponent<FollowTrackingCamera3>().enableZoom = true;
    }
}
