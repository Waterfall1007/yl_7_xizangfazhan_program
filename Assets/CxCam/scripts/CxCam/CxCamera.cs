using LitJson;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class CxCamera : MonoBehaviour
{
    public static CxCamera instance;

    public FollowTrackingCamera3 mFollowTrackingCam;
    public Transform target;

    public cxCameraPointsRoot camPointsRoot;

    private void Awake()
    {
        instance=this;
        readFromFile();
    }

    /// <summary>
    /// 将当前摄像头视野添加到配置文件里
    /// </summary>
    /// <param name="_id"></param>
    public void addPoint(string _id)
    {
        //如果ID为空 则不能添加到数据里
        if (string.IsNullOrEmpty(_id))
        {
            Debug.LogError("添加失败！CameraID不能为空！");
            return;
        }
        cxCameraItem mData = new cxCameraItem();

       

        //如果之前保存了此ID的视野，则刷新到当前最新视野数据
        if (camPointsRoot.camPoints.Find(e =>e.id == _id)!=null)
        {
            cxCameraItem cdata = camPointsRoot.camPoints.Find(e => e.id == _id);

            cdata.targetPosition = new MyVectorX(target.position);
            cdata.rotation = new MyVectorX(mFollowTrackingCam.rotationXAxis, mFollowTrackingCam.rotationYAxis, 0);
            cdata.distance = mFollowTrackingCam.distance;

        }
        else
        {
            mData.id = _id;
            mData.targetPosition = new MyVectorX(target.position);
            mData.rotation = new MyVectorX(mFollowTrackingCam.rotationXAxis, mFollowTrackingCam.rotationYAxis, 0);
            mData.distance = mFollowTrackingCam.distance;
            camPointsRoot.camPoints.Add(mData);


        }


        saveToFile();
    }

    /// <summary>
    /// 删除摄像头点位数据
    /// </summary>
    /// <param name="_id"></param>
    public void deletePoint(string _id)
    {

        //如果ID为空 则不能添加到数据里
        if (string.IsNullOrEmpty(_id))
        {
            Debug.LogError("删除失败！CameraID不能为空！");
            return;
        }

        if (camPointsRoot.camPoints.Find(e => e.id == _id) != null)
        {
            cxCameraItem cdata = camPointsRoot.camPoints.Find(e => e.id == _id);
            camPointsRoot.camPoints.Remove(cdata);

            saveToFile();
        }
        else
        {
            Debug.LogError("删除失败！未找到此ID");
        }


    }




    /// <summary>
    /// 根据ID飞到对应位置
    /// </summary>
    /// <param name="_id"></param>
    public void flyPoint(string _id)
    {
        if (camPointsRoot.camPoints.Find(e => e.id ==_id)!=null)
        {
            cxCameraItem cdata = camPointsRoot.camPoints.Find(e => e.id == _id);
             mFollowTrackingCam.ChangeState(cdata.rotation.toVector3(),cdata.targetPosition.toVector3(),cdata.distance, CameraState.FocuseTarget);


        }


    }
    /// <summary>
    /// 保存到本地文件
    /// </summary>
    public void saveToFile()
    {
        string cData = JsonUtility.ToJson(camPointsRoot);
        //Debug.Log("写入摄像头数据到文件: "+cData);

        FileTools.SaveConfigFile(Global.CxCameraInfoFile, cData);


    }




    /// <summary>
    /// 从本地文件读取数据
    /// </summary>
    public void readFromFile()
    {

        string cjson = FileTools.ReadConfigFile(Global.CxCameraInfoFile);

        camPointsRoot = JsonUtility.FromJson<cxCameraPointsRoot>(cjson);

    }

    //配置文件记录的摄像头所有点位
    [System.Serializable]
    public class cxCameraPointsRoot
    {
        public cxCameraPointsRoot()
        {
            camPoints = new List<cxCameraItem>();
        }
        public List<cxCameraItem> camPoints;

    }


    //摄像头单个点位数据结构
    [System.Serializable]
    public class cxCameraItem
    {
        public cxCameraItem()
        {

        }

        public string id;

        public MyVectorX targetPosition;

        public float distance;

        public MyVectorX rotation;


    }
    //坐标数据 代替vector3,防止序列化时出错
    [System.Serializable]
    public class MyVectorX
    {
        public MyVectorX()
        {

        }
        public MyVectorX(Vector3 cv)
        {
            x = cv.x; y= cv.y; z= cv.z;
        }
        public MyVectorX(float _x,float _y,float _z)
        {
            x= _x; y= _y; z= _z;
        }
        public Vector3 toVector3()
        {
            return new Vector3(x, y, z);
        }
        public float x; 
        public float y; 
        public float z; 
        public float w;


    }

}
