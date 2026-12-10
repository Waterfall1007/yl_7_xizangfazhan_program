using System;
using System.Collections;
using DG.Tweening;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Serialization;
using UnityEngine.UIElements;

/// <summary>
/// 聚焦目标的相机
/// </summary>
public class FollowTrackingCamera3 : MonoBehaviour
{
    public static FollowTrackingCamera3 _Instance;


    #region 000 公有变量-------------------------------------------------------------

    // Camera target to look at.
    //相机跟随目标
    [Header(" 0 相机聚焦的物体")] public Transform defaultTarget;

    // Options.           
    //public bool doRotate;
    //相机旋转以及缩放功能开关
    [Header(" 1.1 允许相机放缩")]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    public bool enableZoom;

    [Header(" 1.2 允许相机旋转")] public bool enableRotate;
    [Header(" 1.3 允许相机拖拽")] public bool enableDrag;


    [Header(" 2.1 相机缩放灵敏度最大值 滚轮滚动单步长度")]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    public float zoomStep = 60f;

    /// <summary>
    /// 缩放因子
    /// </summary>
    public static float zoomFactor = 1f;


    [Header(" 2.2 相机旋转灵敏度最大值")] public float rotateSpeed = 6.0f;
    public static float rotateSpeedFactor = 1f;

    [Header(" 2.3 拖拽鼠标灵敏度最大值")] public float dragSpeed = 100f;
    public static float dragSpeedFactor = 1f;


    // Exposed vars for the camera position from the target.
    //从目标到摄像机位置的外露vars.
    [Header("相机距离目标距离")]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    public float height = 20f;

    [Header("相机距离目标距离")] public float distance = 20f;
    /// <summary>
    /// 相机绕Y轴的旋转值
    /// </summary>
    [Header("相机绕Y轴的旋转值")] public float rotationYAxis = 230.0f;

    /// <summary>
    /// 相机绕X轴的旋转值
    /// </summary>
    [Header("相机绕x轴的旋转值")] public float rotationXAxis = -8.0f;



    [Header(" 3.1.1 最大相机角度限制")]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    public float maxAngle = 90;

    [Header(" 3.1.2 最小相机角度限制")]
    public float minAngle = 20;


    // Camera limits.
    //相机移动范围
    [Header(" 3.2.1 相机与目标的距离限制 min")]
    public float min = 10f;
    [Header(" 3.2.2 相机与目标的距离限制 max")] public float max = 60;


    [Header(" 3.3.1 最小相机的目标xyz范围限制")]
    public Vector3 minTargetRange = new Vector3(-100000f, -100000f, -100000f);
    [Header(" 3.3.2 最大相机的目标xyz范围限制")]
    public Vector3 maxTargetRange = new Vector3(100000f, 100000f, 100000f);


    // The movement amount when zooming.缩放时的移动量。


    /// <summary>
    /// 相机模拟缩放惯性时间
    /// </summary>
    [Header("相机的惯性模拟时间长度 长时间惯性/短时间惯性")]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    [Space]
    public float zoomInertiaTime = 5f;

    [Header("平滑补间时间")] public float smoothTime = 2f;









    #endregion


    #region 000 私有变量----------------------------------------------------------------------------

    /// <summary>
    /// 相机想要到达的高度
    /// </summary>
    private float heightWanted;

    /// <summary>
    /// 相机想要到达的距离
    /// </summary>
    private float distanceWanted;



    /// <summary>
    /// 相机在X轴的速度
    /// </summary>
    [Header("每帧x轴的旋转加值")] [SerializeField] float velocityX = 0.0f;

    /// <summary>
    /// 相机在Y轴的速度
    /// </summary>
    [Header("每帧y轴的旋转加值")] [SerializeField] float velocityY = 0.0f;

    //两根手指
    /// <summary>
    /// 多点操作 记录第一次触摸
    /// </summary>
    private Touch oldTouch1;

    /// <summary>
    /// 多点操作 记录第二次触摸
    /// </summary>
    private Touch oldTouch2;
    //Vector2 m_screenPos = Vector2.zero; //记录手指触碰的位置


    // Result vectors.
    /// <summary>
    /// 缩放后坐标
    /// </summary>
    private Vector3 zoomResult; //缩放后坐标

    /// <summary>
    /// 旋转后四元数
    /// </summary>
    private Quaternion rotationResult;

    /// <summary>
    /// 目标调整位置
    /// </summary>
    private Vector3 targetAdjustedPosition;

    /// <summary>
    /// 自转
    /// </summary>
    private Quaternion rotation;



    #endregion

    #region 001  unity生命周期====================================================================================

    private void Awake()
    {
        _Instance = this;
    }

    void Start()
    {

        //StartCoroutine(OnMouseDown());
    }

   

    #endregion

    #region 002 初始化函数===========================================================================================



    #endregion




    /// <summary>
    /// 相机移动
    /// </summary>
    /// <param name="quaternion"> 相机目标旋转</param>
    /// <param name="distance">相机距离目标距离</param>
    /// <param name="targetPosition">相机的目标距离</param>
    void MoveCamera(Vector3 quaternion, float distance, Vector3 targetPosition)
    {
        Quaternion toRotation = Quaternion.Euler(quaternion); //每帧目标旋转
        Quaternion rotation = toRotation;
        
        Vector3 negDistance = new Vector3(0.0f, 0.0f, -distance);
        //相机跟随
        Vector3 position = rotation * negDistance + targetPosition;

       
        //改变相机Rotation，从而旋转相机
        transform.rotation = rotation;


        //将缩放后的坐标作为相机的当前坐标位置
        transform.position = position;
    }

    #region 003 unity生命周期 LateUpdate==============================================================================

    void LateUpdate()
    {

        // Check target.
        //检测目标是否存在
        if (!defaultTarget && !EventSystem.current.IsPointerOverGameObject())
        {
            Debug.LogError(
                "This camera has no target, you need to assign a target in the inspector.||该摄像机没有目标，您需要在检查器中分配一个目标");
            return;
        }


        if (enableZoom && !EventSystem.current.IsPointerOverGameObject()) //处理相机与目标物体距离放缩//相机视角缩放  
        {
            HandleZoom();
        } //处理相机与目标物体距离放缩结束//相机视角缩放结束


        if (enableRotate) //处理相机旋转//相机视角旋转
        {
            HandleRotate();
        } //处理相机旋转结束


        if (enableDrag && cameraCurrentState != CameraState.Tarck) //----------处理相机拖拽//如果允许拖拽 
        {
            HandleDrag();
        } //-------------相机拖拽结束


        if (cameraCurrentState == CameraState.FocuseTarget && enableFollow)
        {
            HandleRefocus();
        }


        if (enableFollow == false)
        {
            velocityX = velocityY = 0;
            dragValue.x = dragValue.y = 0;
            return;

        }


        MoveCamera(new Vector3(rotationXAxis, rotationYAxis, 0), distance, defaultTarget.position);


        velocityX = Mathf.Lerp(velocityX, 0, Time.deltaTime * smoothTime);
        if (Math.Abs(velocityX) < 0.002f) velocityX = 0f;
        velocityY = Mathf.Lerp(velocityY, 0, Time.deltaTime * smoothTime);
        if (Math.Abs(velocityY) < 0.002f) velocityY = 0f;


        //递减拖拽
        dragValue.x = Mathf.Lerp(dragValue.x, 0, Time.deltaTime * smoothTime);
        if (Math.Abs(dragValue.x) < 0.002f) dragValue.x = 0f;
        dragValue.y = Mathf.Lerp(dragValue.y, 0, Time.deltaTime * smoothTime);
        if (Math.Abs(dragValue.y) < 0.002f) dragValue.y = 0f;
    }

    #endregion





    #region 重聚焦

    [Header("重聚焦的默认距离")]
    public float refocusDistance = 100;

    /// <summary>
    /// 处理重聚焦
    /// </summary>
    private void HandleRefocus()
    {
        if ((Input.GetMouseButtonDown(1)) && !EventSystem.current.IsPointerOverGameObject()) //Input.GetMouseButton(2) || 
        {
            Ray ray = Camera.main.ScreenPointToRay(Input.mousePosition);

            RaycastHit hitInfo;

            bool b = Physics.Raycast(ray, out hitInfo,10000f);
            if (b)
            {
                ChangeState(new Vector3(rotationXAxis, rotationYAxis, 0), new Vector3(hitInfo.point.x, hitInfo.point.y+1.5f, hitInfo.point.z) 
                , refocusDistance, CameraState.FocuseTarget);

            }
        }

    }
    public void HandleRefocus(GameObject OBJ, int Distance, Action callback)
    {
        try
        {
            ChangeState(new Vector3(rotationXAxis, rotationYAxis, 0), OBJ.transform.position
              , Distance, CameraState.FocuseTarget, callback);
        }
        catch (Exception)
        {


        }

    }
    public void HandleRefocus(GameObject OBJ, float Distance, float height )
    {
        try
        {
            ChangeState(new Vector3(rotationXAxis, rotationYAxis, 0),new Vector3 (OBJ.transform.position.x, OBJ.transform.position.y+ height, OBJ.transform.position.z) 
              , Distance, CameraState.FocuseTarget);
        }
        catch (Exception)
        {


        }

    }
    public void HandleRefocus(Vector3 v3, int Distance)
    {
        try
        {
            ChangeState(new Vector3(rotationXAxis, rotationYAxis, 0), v3
              , Distance, CameraState.FocuseTarget);
        }
        catch (Exception)
        {


        }

    }

    #endregion



    #region 005 相机处理旋转 放缩 拖拽=========================================================================================

    /// <summary>
    /// 处理旋转
    /// </summary>
    private void HandleRotate()
    {
        //print("水平" + Input.GetAxis("Horizontal"));
        //print("竖直" + Input.GetAxis("Vertical"));

        if ((Input.GetMouseButton(0)) && !EventSystem.current.IsPointerOverGameObject()) //Input.GetMouseButton(2) || 
        {
            // print("欧拉角"+transform.eulerAngles);
            velocityX += rotateSpeedFactor * rotateSpeed * Input.GetAxis("Mouse X") * 0.02f; //每帧移动距离转化旋转值
            velocityY += rotateSpeedFactor * rotateSpeed * Input.GetAxis("Mouse Y") * 0.02f;
        }

        rotationYAxis += velocityX; //旋转值相加
        rotationXAxis -= velocityY;
        if (rotationXAxis >= maxAngle)
        {
            rotationXAxis = maxAngle;
        }
        else if (rotationXAxis <= minAngle)
        {
            rotationXAxis = minAngle;
        }
    }

    /// <summary>
    /// LateUpdate每帧处理缩放
    /// </summary>
    private void HandleZoom()
    {
        //print(doRotate);
        //if (Input.touchCount <= 0)
        //{
        //    return;
        //}
        float mouseInput;
        if (Input.touchCount > 1 && !EventSystem.current.IsPointerOverGameObject())
        {
            Touch newTouch1 = Input.GetTouch(0); //获取第一个触点
            Touch newTouch2 = Input.GetTouch(1); //获取第二个触点
            //第2点刚开始接触屏幕, 只记录，不做处理  
            if (newTouch2.phase == TouchPhase.Began)
            {
                oldTouch2 = newTouch2;
                oldTouch1 = newTouch1;
                //return;
            }

            //计算老的两点距离和新的两点间距离，变大要放大模型，变小要缩放模型  
            float oldDistance = Vector2.Distance(oldTouch1.position, oldTouch2.position);
            float newDistance = Vector2.Distance(newTouch1.position, newTouch2.position);
            //两个距离只差，为正表示放大，为负表示缩小
            float offset = newDistance - oldDistance;

            heightWanted -= zoomStep * zoomFactor * offset / (1000f);
            distanceWanted -= zoomStep * zoomFactor * offset / (1000f);
        }

        // Record our mouse input.  If we zoom add this to our height and distance.
        //记录鼠标滚轮滚动时的变量 并赋值记录
        //mouseInput特性：正常状态为0；滚轮前推一格变为+0.1一次，后拉则变为-0.1一次
        // Input.GetAxis("Mouse ScrollWheel");
        if (Input.touchCount <= 0)
        {
            mouseInput = Input.GetAxis("Mouse ScrollWheel");

            heightWanted -= zoomStep * zoomFactor * mouseInput;
            distanceWanted -= zoomStep * zoomFactor * mouseInput;
        }
        //print("+++"+mouseInput);

        // Make sure they meet our min/max values.
        //限制相机高度范围 
        heightWanted = Mathf.Clamp(heightWanted, min, max);
        distanceWanted = Mathf.Clamp(distanceWanted, min, max);
        //差值计算，动态修改相机高度值（平滑的变化）
        height = Mathf.Lerp(height, heightWanted, Time.deltaTime * zoomInertiaTime);
        distance = Mathf.Lerp(distance, distanceWanted, Time.deltaTime * zoomInertiaTime);


    }

    #region 004 用于拖拽的属性

    /// <summary>
    /// 拖拽值
    /// </summary>
    Vector2 dragValue = Vector2.zero;

    #endregion

    /// <summary>
    /// LateUpdate每帧处理拖拽
    /// </summary>
    private void HandleDrag()
    {
        Vector3 screenPoint = Camera.main.WorldToScreenPoint(defaultTarget.position);
        //Debug.Log(screenPoint);

        if (Input.GetMouseButton(2) && !EventSystem.current.IsPointerOverGameObject()) //如果鼠标中间被按下
        {
            if (Mathf.Abs(Input.GetAxis("Mouse X")) > 0.02f
                || Mathf.Abs(Input.GetAxis("Mouse Y")) > 0.02f) //如果鼠标移动了
            {
                dragValue.x += dragSpeedFactor * dragSpeed * Input.GetAxis("Mouse X") * 0.05f;
                dragValue.y += dragSpeedFactor * dragSpeed * Input.GetAxis("Mouse Y") * 0.05f;
            }
        }

        if (Mathf.Abs(dragValue.x) > 0.0000002f || Mathf.Abs(dragValue.y) > 0.0000002f)
        {
            Vector2 newMousePosition = new Vector2(Input.mousePosition.x, Input.mousePosition.y);

            Vector3 newMoveToWorldPosition;


            //Debug.Log("鼠标位移率: " + dragValue.x + "   " + dragValue.y);

            Vector3 oldMouseWorldPosition;

            oldMouseWorldPosition = Camera.main.ScreenToWorldPoint(
                new Vector3(newMousePosition.x, newMousePosition.y,
                    screenPoint.z)); //将这一帧的鼠标坐标转化三维世界坐标

            newMoveToWorldPosition = Camera.main.ScreenToWorldPoint(
                new Vector3(newMousePosition.x + dragValue.x, newMousePosition.y + dragValue.y,
                    screenPoint.z)); //将这一帧的鼠标坐标转化三维世界坐标

            Vector3 offSize = oldMouseWorldPosition - newMoveToWorldPosition;

            //Debug.Log("移动到新位置"+ newMoveToWorldPosition);
            defaultTarget.position += offSize;

            defaultTarget.position = new Vector3(Mathf.Clamp(
              defaultTarget.position.x, minTargetRange.x, maxTargetRange.x),
              Mathf.Clamp(defaultTarget.position.y, minTargetRange.y, maxTargetRange.y),
              Mathf.Clamp(defaultTarget.position.z, minTargetRange.z, maxTargetRange.z));
        }
    }


    #endregion



    /// <summary>
    /// 刷新状态
    /// </summary>
    public void RefashState()
    {
        switch (cameraCurrentState)
        {
            case CameraState.Roming:
                BanMouseInput();//禁止输入
                BanCameraMove();//禁止相机移动
                break;
            case CameraState.FocuseTarget:
                EnableCameraMove();//允许相机移动
                AllowMouseInput();//允许鼠标输入
                break;
        }
    }

    ////禁止相机移动
    //public void CameraMoveJZ()
    //{
    //   // BanMouseInput();//禁止输入
    //   // Invoke("BanCameraMove", 1f);//禁止相机移动
    //}

    ////允许相机移动
    //public void CameraMoveYX()
    //{
    //   // Invoke("EnableCameraMove",1f);//允许相机移动
    //    AllowMouseInput();//允许鼠标输入

    //}

    /// <summary>
    /// 相机切换状态
    /// </summary>
    /// <param name="rotation">目标旋转(x,y,0)</param>
    /// <param name="position">目标想要到达的坐标</param>
    /// <param name="distance">距离目标的距离</param>
    public void ChangeState(Vector3 rotation, Vector3 position, float distance, CameraState cameraState)
    {

        switch (cameraState)
        {
            case CameraState.Roming://如果是漫游状态
                cameraCurrentState = CameraState.Roming;
                BanMouseInput();//禁止输入
                BanCameraMove();//禁止相机移动
                break;
            case CameraState.FocuseTarget://如果是定义视角状态
                cameraCurrentState = CameraState.FocuseTarget;
                EnableCameraMove();//允许相机移动
                AllowMouseInput();//允许鼠标输入
                Init(rotation, position, distance);
                break;
        }

    }
    public void ChangeState(Vector3 rotation, Vector3 position, float distance, CameraState cameraState, Action callback)
    {

        switch (cameraState)
        {
            case CameraState.Roming://如果是漫游状态
                cameraCurrentState = CameraState.Roming;
                BanMouseInput();//禁止输入
                BanCameraMove();//禁止相机移动
                break;
            case CameraState.FocuseTarget://如果是定义视角状态
                cameraCurrentState = CameraState.FocuseTarget;
                EnableCameraMove();//允许相机移动
                AllowMouseInput();//允许鼠标输入
                Init(rotation, position, distance, callback);
                break;
        }

    }

    public void LeaveTrackingState()
    {
        defaultTarget.SetParent(null);
        //        defaultTarget.GetComponent<TEstPosition>().enabled = false;
    }

    /// <summary>
    /// 相机切换状态到跟踪
    /// </summary>
    /// <param name="rotation">目标旋转(x,y,0)</param>
    /// <param name="position">目标想要到达的坐标</param>
    /// <param name="distance">距离目标的距离</param>
    public void ChangeToTrackState(Transform trackTarget, Vector3 rotation, float distance, CameraState cameraState)
    {


        if (cameraState == CameraState.Tarck)

        {
            cameraCurrentState = CameraState.Tarck;
            EnableCameraMove();//允许相机移动
            AllowMouseInput();//允许鼠标输入
            Init(rotation, trackTarget, distance);
        }


    }
    /// <summary>
    /// 相机切换状态到跟踪
    /// </summary>
    /// <param name="rotation">目标旋转(x,y,0)</param>
    /// <param name="position">目标想要到达的坐标</param>
    /// <param name="distance">距离目标的距离</param>
    public void ChangeToTrackState(Transform trackTarget, Vector3 rotation, float distance, CameraState cameraState, float height)
    {


        if (cameraState == CameraState.Tarck)

        {
            cameraCurrentState = CameraState.Tarck;
            EnableCameraMove();//允许相机移动
            AllowMouseInput();//允许鼠标输入
            Init(rotation, trackTarget, distance, height);
        }


    }

    /// <summary>
    /// 初始化位置
    /// </summary>
    /// <param name="rotation">目标旋转(x,y,0)</param>
    /// <param name="position">目标想要到达的坐标</param>
    /// <param name="distance">距离目标的距离</param>
    public void Init(Vector3 rotation, Transform trackTransform, float distance)
    {
        //Debug.Log(rotation);
        rotationXAxis = rotationXAxis % 360f;//避免旋转大于360
        rotationYAxis = rotationYAxis % 360f;//避免旋转大于360
        //Debug.Log(rotation);

        EnableCameraMove();


        currentTargetParent = trackTransform;




        DOTween.To(Getter, Setter, rotation, 1f); //相机旋转


        defaultTarget.SetParent(null);
        defaultTarget.DOLocalMove(trackTransform.position, 1f);

        DOTween.To(() => Vector3.Distance(defaultTarget.transform.position, this.transform.position), value =>
        {
            this.distance = this.height = heightWanted = distanceWanted = value;
        }, distance, 1f);


        Invoke(nameof(AllowMouseInput), 1f);

        Invoke(nameof(SetTargetParent), 1.2f);

    }
    /// <summary>
    /// 初始化位置
    /// </summary>
    /// <param name="rotation">目标旋转(x,y,0)</param>
    /// <param name="position">目标想要到达的坐标</param>
    /// <param name="distance">距离目标的距离</param>
    public void Init(Vector3 rotation, Transform trackTransform, float distance, float height)
    {
        //Debug.Log(rotation);
        rotationXAxis = rotationXAxis % 360f;//避免旋转大于360
        rotationYAxis = rotationYAxis % 360f;//避免旋转大于360
        //Debug.Log(rotation);

        EnableCameraMove();


        currentTargetParent = trackTransform;




        DOTween.To(Getter, Setter, rotation, 1f); //相机旋转


        defaultTarget.SetParent(null);
        defaultTarget.DOLocalMove(new  Vector3(trackTransform.position.x, trackTransform.position.y+ height, trackTransform.position.z), 1f);

        DOTween.To(() => Vector3.Distance(new Vector3(trackTransform.position.x, trackTransform.position.y + height, trackTransform.position.z), this.transform.position), value =>
        {
            this.distance = this.height = heightWanted = distanceWanted = value;
        }, distance, 1f);


        Invoke(nameof(AllowMouseInput), 1f);

        StartCoroutine(DelayToInvoke.DelayToInvokeDo(() =>
        {
            SetTargetParent1(height);

        }, (1.2f)));
       
    }

    public void Init(Vector3 rotation, Vector3 position, float distance, Action callback)
    {
        //Debug.Log(rotation);
        rotationXAxis = rotationXAxis % 360f;//避免旋转大于360
        rotationYAxis = rotationYAxis % 360f;//避免旋转大于360
        //Debug.Log(rotation);

        EnableCameraMove();


        if (Mathf.Abs(this.transform.rotation.eulerAngles.y - rotation.y) > 180)
        {
            if (rotation.y > transform.rotation.eulerAngles.y)
            {
                rotation.y -= 360;
            }
            else if (rotation.y < transform.rotation.eulerAngles.y)
            {
                rotation.y += 360;
            }
        }


        DOTween.To(Getter, Setter, rotation, 1f); //相机旋转


        defaultTarget.SetParent(null);
        defaultTarget.DOLocalMove(position, 1f).OnComplete(() => { callback.Invoke(); });

        DOTween.To(() => Vector3.Distance(defaultTarget.transform.position, this.transform.position), value =>
        {
            this.distance = this.height = heightWanted = distanceWanted = value;
        }, distance, 1f);


        Invoke(nameof(AllowMouseInput), 1f);
    }

    private Transform currentTargetParent = null;



    private void SetTargetParent()
    {
        defaultTarget.SetParent(currentTargetParent);
        // Debug.LogError($"设置完父对象后的坐标: {defaultTarget.position}");
        defaultTarget.transform.localPosition = Vector3.zero;
        // Debug.LogError($"设置位置为0后的坐标: {defaultTarget.position}");
        defaultTarget.localEulerAngles = Vector3.zero;
        //Debug.LogError($"设置旋转为0后的坐标: {defaultTarget.position}");


        //defaultTarget.GetComponent<TEstPosition>().enabled = true;
        //defaultTarget.transform.localRotation.ToAngleAxis(Vector3.zero);
    }
    private void SetTargetParent1( float height)
    {
        defaultTarget.SetParent(currentTargetParent);
        // Debug.LogError($"设置完父对象后的坐标: {defaultTarget.position}");
        defaultTarget.transform.localPosition = new Vector3(0, height, 0);
        // Debug.LogError($"设置位置为0后的坐标: {defaultTarget.position}");
        defaultTarget.localEulerAngles = Vector3.zero;
        //Debug.LogError($"设置旋转为0后的坐标: {defaultTarget.position}");


        //defaultTarget.GetComponent<TEstPosition>().enabled = true;
        //defaultTarget.transform.localRotation.ToAngleAxis(Vector3.zero);
    }
    /// <summary>
    /// 初始化位置
    /// </summary>
    /// <param name="rotation">目标旋转(x,y,0)</param>
    /// <param name="position">目标想要到达的坐标</param>
    /// <param name="distance">距离目标的距离</param>
    public void Init(Vector3 rotation, Vector3 position, float distance)
    {
        //Debug.Log(rotation);
        rotationXAxis = rotationXAxis % 360f;//避免旋转大于360
        rotationYAxis = rotationYAxis % 360f;//避免旋转大于360
        //Debug.Log(rotation);

        EnableCameraMove();


        if (Mathf.Abs(this.transform.rotation.eulerAngles.y - rotation.y) > 180)
        {
            if (rotation.y > transform.rotation.eulerAngles.y)
            {
                rotation.y -= 360;
            }
            else if (rotation.y < transform.rotation.eulerAngles.y)
            {
                rotation.y += 360;
            }
        }


        DOTween.To(Getter, Setter, rotation, 1f); //相机旋转


        defaultTarget.SetParent(null);
        defaultTarget.DOLocalMove(position, 1f);

        DOTween.To(() => Vector3.Distance(defaultTarget.transform.position, this.transform.position), value =>
        {
            this.distance = this.height = heightWanted = distanceWanted = value;
        }, distance, 1f);


        Invoke(nameof(AllowMouseInput), 1f);
    }

    void Setter(Vector3 v)
    {
        //Debug.Log(v);
        rotationXAxis = v.x;
        rotationYAxis = v.y;
    }


    Vector3 Getter()
    {
        Vector3 rotationEulerAngles = this.transform.rotation.eulerAngles;//将当前相机旋转转为垂直与水平旋转
        rotationXAxis = rotationEulerAngles.x;
        rotationYAxis = rotationEulerAngles.y;
        return new Vector3(rotationXAxis, rotationYAxis, 0);
    }


    /// <summary>
    /// 允许相机移动
    /// </summary>
    public void EnableCameraMove()
    {
        enableFollow = true;
    }

    /// <summary>
    /// 禁止相机移动
    /// </summary>
    public void BanCameraMove()
    {
        enableFollow = false;
    }


    /// <summary>
    /// 阻断鼠标输入
    /// </summary>
    public void BanMouseInput()
    {
        enableZoom = false;
        enableRotate = false;
        enableDrag = false;
    }


    public void BanMouseRotateInput()
    {
        enableRotate = false;
    }
    public void BanMouseDragInput()
    {
        enableDrag = false;
    }

    /// <summary>
    /// 允许鼠标输入
    /// </summary>
    public void AllowMouseInput()
    {
        enableZoom = true;
        enableRotate = true;
        enableDrag = true;
    }


    /// <summary>
    /// 是否允许相机移动旋转
    /// </summary>
    private bool enableFollow = false;



    /// <summary>
    /// 相机状态
    /// </summary>
    [Header("相机的当前状态")]
    public CameraState cameraCurrentState = CameraState.Roming;


}

public enum CameraState
{
    /// <summary>
    /// 默认状态
    /// </summary>
    Default,

    /// <summary>
    /// 漫游状态
    /// </summary>
    Roming,

    /// <summary>
    /// 定义视角状态 聚焦目标状态
    /// </summary>
    FocuseTarget,

    /// <summary>
    /// 跟踪
    /// </summary>
    Tarck



}