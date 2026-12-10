using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class TouchAndMouse : MonoBehaviour
{
    public void Update()
    {
        if (active)
        {
            updateTouch();
            updateMouse();
            updateTouchForbid();
        }
        else
        {
            isMsDown = false;
        }
    }

    public bool active;
    public int tCount;
    int lstTouchCount;
    float touchStartTime;
    Vector2 touchDownPos;
    float orgTScaleDis;
    float lstTScaleDis;
    float tTScaleDis;
    float deltaTDis;
    Vector2 lstTouchPos;
    public float touchScaleSpeed = 1.0f;
    public LayerMask clickMaks;
    public void updateTouch()
    {
        tCount = Input.touchCount;
        if (tCount > 0)
        {
            if (tCount == 1)
            {
                if (lstTouchCount != 1)
                {
                    touchDownPos = Input.touches[0].position;
                    touchStartTime = Time.time;
                }
                else
                {
                    Vector2 delta = Input.touches[0].position - lstTouchPos;
                    dowmMs = -1;
                    if (delta.magnitude > 0.0f)
                    {
                        onInternalDrag(delta);
                    }
                }
                lstTouchPos = Input.touches[0].position;
            }
            if (tCount == 2)
            {
                tTScaleDis = Vector2.Distance(Input.touches[0].position, Input.touches[1].position);
                if (lstTouchCount != 2)
                {
                    orgTScaleDis = tTScaleDis;
                    touchStartTime = Time.time;
                }
                else
                {
                    deltaTDis = tTScaleDis - lstTScaleDis;
                    if (Mathf.Abs(deltaTDis) > 0.0f)
                    {
                        onIntenalScale(deltaTDis * touchScaleSpeed);
                    }
                    
                }
                lstTScaleDis = tTScaleDis;
            }
        }
        else
        {
            if (lstTouchCount == 1)
            {
                if (Time.time - touchStartTime < 0.5f &&
                    Vector2.Distance(lstTouchPos, touchDownPos) < 10.0f)
                {
                    onTouchClick(lstTouchPos);
                }
            }
        }
        lstTouchCount = Input.touchCount;
    }
    
    public void resetInput()
    {
        isMsDown = false;
    }

    float mTouchForbid;
    void updateTouchForbid()
    {
        if (Input.touchCount > 1)
        {
            mTouchForbid = 1.0f;
        }
        else
        {
            mTouchForbid -= Time.deltaTime;
        }
    }

    private void onTouchClick(Vector2 _lstTouchPos)
    {
        RaycastHit hit;
        if (Camera.main != null)
        {
            if (Physics.Raycast(Camera.main.ScreenPointToRay(_lstTouchPos), out hit, 1000.0f, clickMaks))
            {
                onClick?.Invoke(hit);
            }
            else
            {
                onClickNull?.Invoke();
            }
        }
        if (mTouchForbid > 0.0f)
        {
            return;
        }
    }

    Vector3 lstMsPos;
    Vector3 msDownPos;
    bool isMsDown;
    float msWheel;
    public float wheelSpeed = 1.0f;
    public int dowmMs;

    public void updateMouse()
    {
        if (tCount > 0)
        {
            return;
        }
        for (int i = 0; i < 3; i++)
        {
            if (Input.GetMouseButtonDown(i) && (IsOverUI.instance == null || !IsOverUI.instance.isOverUI))
            {
                isMsDown = true;
                msDownPos = Input.mousePosition;
                lstMsPos = Input.mousePosition;
                dowmMs = i;
            }
            else if (Input.GetMouseButtonUp(i))
            {
                isMsDown = false;
                if (Vector3.Magnitude(Input.mousePosition - msDownPos) < 5)
                {
                    RaycastHit hit;
                    if (Camera.main != null)
                    {
                        if (Physics.Raycast(Camera.main.ScreenPointToRay(Input.mousePosition), out hit, 1000.0f, clickMaks))
                        {
                            onClick?.Invoke(hit);
                        }
                        else
                        {
                            onClickNull?.Invoke();
                        }
                    }
                }
            }
        }

        if (isMsDown)
        {
            Vector3 delta = Input.mousePosition - lstMsPos;
            if (delta.magnitude > 0.0f)
            {
                onInternalDrag(delta);
            }
            lstMsPos = Input.mousePosition;
        }
        msWheel = Input.GetAxis("Mouse ScrollWheel");
        if (msWheel != 0.0f)
        {
            onIntenalScale(msWheel * wheelSpeed);
        }
    }

    private void onIntenalScale(float _sc)
    {
        //Debug.Log("scale:" + _sc);
        if (onScale != null)
        {
            onScale(_sc);
        }
    }

    private void onInternalDrag(Vector3 _mPos)
    {
         if (onDrag != null)
        {
            onDrag(_mPos, dowmMs);
        }
    }

    public delegate void OnScale(float _sc);
    public delegate void OnDrag(Vector3 _mPos, int _ms);
    public delegate void OnClick(RaycastHit _hit);
    public delegate void OnClickNull();

    public static event OnScale onScale;
    public static event OnDrag onDrag;
    public static event OnClick onClick;
    public static event OnClickNull onClickNull;
}
