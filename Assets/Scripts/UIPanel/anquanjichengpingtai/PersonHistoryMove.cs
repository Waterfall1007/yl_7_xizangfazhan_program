using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class PersonHistoryMove : MonoBehaviour
{
    /// </summary>
    public Coroutine trackCourtine;
    public string poersonID;

    [Header("时间加速最大值")] private float timeMaxFlow = 1;
   
    Queue<DateVector3> queueDateVector3 = new Queue<DateVector3>();
    public void TrackPlayback(List<DateVector3> dateVector3s) {
        queueDateVector3.Clear();

        for (int i = 0; i < dateVector3s.Count /*CheckPointZang(dateVector3s).Count*/; i++)
        {
            queueDateVector3.Enqueue(dateVector3s[i]);
        }

        trackCourtine = StartCoroutine(TrackPlayback(queueDateVector3));

    }


    private List<DateVector3> CheckPointZang(List<DateVector3> dateVector3s)
    {
        Debug.LogError("更改前" + dateVector3s.Count);
        for (int i = 0; i < dateVector3s.Count; i++)
        {
            if (dateVector3s.Count - 1 == i)
            {
                Debug.LogError("更改后" + dateVector3s.Count);

                return dateVector3s;
            }
            if (dateVector3s[i].OBJ.GetValue("pointWz").ToString() != dateVector3s[i + 1].OBJ.GetValue("pointWz").ToString())
            {
                Debug.LogError("i---------------------------" + i);

                for (int q = i; q < dateVector3s.Count - i; q++)
                {
                    if (dateVector3s[q].OBJ.GetValue("pointWz").ToString() != dateVector3s[q + 1].OBJ.GetValue("pointWz").ToString())
                    {
                        Debug.LogError("q---------------------------" + q);

                        if (dateVector3s[q].OBJ.GetValue("arriveTime").ToString().Equals(dateVector3s[q + 1].OBJ.GetValue("arriveTime").ToString()))
                        {
                            dateVector3s.RemoveRange(q, q - i);
                        }
                    }
                }
            }
        }
        return dateVector3s;

    }
    public void ChangetimeMaxFlow(float vuale) {
        timeMaxFlow=vuale; ;
    }
    IEnumerator TrackPlayback(Queue<DateVector3> queue) {

        DateVector3 startDate = null;
        while (queue.Count > 1)
        {
            startDate = queue.Dequeue();

            DateVector3 endDate = queue.Dequeue();
           // long playbackStartTime = (long)(startDate.date) / 1000;
            long playbackStartTime = (long)(startDate.date) ;
            Vector3 playbackStartPosition = startDate.vector3;

           // long playbackEndTime = (long)(endDate.date) / 1000;
            long playbackEndTime = (long)(endDate.date) ;
            Vector3 playbackEndPosition = endDate.vector3;
           

            Vector3 playbackSpeed = (playbackEndPosition - playbackStartPosition) /
                                    (playbackEndTime - playbackStartTime);

            double playbackCurrentTime = playbackStartTime;

            Vector3 playbackCurrentPosition = playbackStartPosition;

            while (playbackCurrentTime < playbackEndTime)
            {
                Vector3 temMoveValue = timeMaxFlow * PersonHistoryManager.Instance.timeFlowRate * Time.deltaTime * playbackSpeed;

                playbackCurrentPosition = temMoveValue + playbackCurrentPosition;

                //方向向量
                Vector3 direct = playbackCurrentPosition - this.transform.position;
                //方向转旋转
                Vector3 eulerAngles = Quaternion.FromToRotation(Vector3.forward, direct).eulerAngles;
                //旋转的x设置为0
                Vector3 newEulerAngles = new Vector3(0, eulerAngles.y, 0);


                //插值旋转    非匀速转向target的位置。（人物运动看起来比较合理）
                this.transform.rotation = Quaternion.Slerp(this.transform.rotation,
                    Quaternion.Euler(newEulerAngles)
                    , timeMaxFlow * PersonHistoryManager.Instance.timeFlowRate * Time.deltaTime);

                //当初始值跟目标角度小于2，就将目标角度赋值给初始角度，让旋转角度是我们需要的角度
                if (Quaternion.Angle(this.transform.rotation, Quaternion.Euler(newEulerAngles)) < 2)
                {
                    this.transform.rotation = Quaternion.Euler(newEulerAngles);
                }

                this.transform.position = playbackCurrentPosition;
                double timeAdd = timeMaxFlow * PersonHistoryManager.Instance.timeFlowRate * Time.deltaTime;
                playbackCurrentTime += timeAdd;

                yield return null;
            }
            startDate = endDate;
        }

}
    private void OnDestroy()
    {
        StopAllCoroutines();
        queueDateVector3 = null;
        
    }
}
