using UnityEngine;
using System.Collections;
using System;
using System.Collections.Generic;

[Serializable]
public class MyVectorX : System.Object {

    public float x;
    public float y;
    public float z;
    public float w;

    public void exchangeXZ()
    {
        float _x = x;
        x = z;
        z = _x;
    }

    public static List<Vector3> toVector3List(MyVectorX[] _vx)
    {
        List<Vector3> res = new List<Vector3>();
        for (int i = 0; i < _vx.Length; ++i)
        {
            res.Add(_vx[i].toVector3());
        }
        return res;
    }

    public static List<Vector3> toVector3List(List<MyVectorX> _vx)
    {
        List<Vector3> res = new List<Vector3>();
        for (int i = 0; i < _vx.Count; ++i)
        {
            res.Add(_vx[i].toVector3());
        }
        return res;
    }

    public static List<Vector2> toVector2List(List<MyVectorX> _vx)
    {
        List<Vector2> res = new List<Vector2>();
        for (int i = 0; i < _vx.Count; ++i)
        {
            res.Add(_vx[i].toVector2());
        }
        return res;
    }

    public static List<MyVectorX> toMyList(Vector3[] _v)
    {
        List<MyVectorX> res = new List<MyVectorX>();
        for (int i = 0; i < _v.Length; ++i)
        {
            res.Add(new MyVectorX(_v[i]));
        }
        return res;
    }

    public static List<MyVectorX> toMyList(List<Vector3> _v)
    {
        if (_v == null || _v.Count == 0)
        {
            return null;
        }
        List<MyVectorX> res = new List<MyVectorX>();
        for (int i = 0; i < _v.Count; ++i)
        {
            res.Add(new MyVectorX(_v[i]));
        }
        return res;
    }

    public static List<MyVectorX> toMyList(Vector2[] _v)
    {
        List<MyVectorX> res = new List<MyVectorX>();
        for (int i = 0; i < _v.Length; ++i)
        {
            res.Add(new MyVectorX(_v[i]));
        }
        return res;
    }

    public static List<MyVectorX> toMyList(List<Vector2> _v)
    {
        List<MyVectorX> res = new List<MyVectorX>();
        for (int i = 0; i < _v.Count; ++i)
        {
            res.Add(new MyVectorX(_v[i]));
        }
        return res;
    }

    public static Vector3[] toVector3Array(MyVectorX[] _vx)
    {
        Vector3[] res = new Vector3[_vx.Length];
        for (int i = 0; i < _vx.Length; ++i)
        {
            res[i] = _vx[i].toVector3();
        }
        return res;
    }

    public static bool dataEqual(MyVectorX _a, MyVectorX _b)
    {
        if (_a != null && _b != null)
        {
            if (_a.x != _b.x || _a.y != _b.y || _a.z != _b.z || _a.w != _b.w)
            {
                return false;
            }
        }
        return true;
    }

    public override string ToString()
    {
        string _fmt = "N2";
        return "(" + x.ToString(_fmt) + "," + y.ToString(_fmt) + "," + z.ToString(_fmt) + "," + w.ToString(_fmt) + ")";
    }

    public string ToV3String()
    {
        string _fmt = "N0";
        return "(" + x.ToString(_fmt) + "," + y.ToString(_fmt) + "," + z.ToString(_fmt) + ")";
    }

    /// <summary>
    /// 比较A,B有几个维度相同
    /// </summary>
    /// <param name="_a"></param>
    /// <param name="_b"></param>
    /// <param name="_dCt"></param>
    /// <returns>返回值中，如果维度相同，则为1，否则为0</returns>
    public static MyVectorX dimension3dCompare(MyVectorX _a, MyVectorX _b)
    {
        MyVectorX res = new MyVectorX();
        if (_a.x == _b.x)
        {
            res.x = 1;
        }
        if (_a.y == _b.y)
        {
            res.y = 1;
        }
        if (_a.z == _b.z)
        {
            res.z = 1;
        }
        return res;
    }

    /// <summary>
    /// 非运算，0变1，非零变0
    /// </summary>
    /// <param name="_a"></param>
    /// <returns></returns>
    public static MyVectorX operator !(MyVectorX _a)
    {
        MyVectorX res = new MyVectorX();
        if (_a.x == 0)
        {
            res.x = 1;
        }
        else
        {
            res.x = 0;
        }
        if (_a.y == 0)
        {
            res.y = 1;
        }
        else
        {
            res.y = 0;
        }
        if (_a.z == 0)
        {
            res.z = 1;
        }
        else
        {
            res.z = 0;
        }
        if (_a.w == 0)
        {
            res.w = 1;
        }
        else
        {
            res.w = 0;
        }
        return res;
    }

    public static MyVectorX one(int _dir)
    {
        switch(_dir)
        {
            case 0:
            return new MyVectorX(1.0f, 0.0f, 0.0f);
            case 1:
            return new MyVectorX(0.0f, 1.0f, 0.0f);
            case 2:
            return new MyVectorX(0.0f, 0.0f, 1.0f);
            case 3:
            return new MyVectorX(0.0f, 0.0f, 0.0f, 1.0f);
        }
        return new MyVectorX();
    }

    public static MyVectorX operator +(MyVectorX _a, MyVectorX _b)
    {
        return new MyVectorX(_a.x + _b.x, _a.y + _b.y, _a.z + _b.z, _a.w + _b.w);
    }

    public static MyVectorX operator +(MyVectorX _a, Vector3 _b)
    {
        return new MyVectorX(_a.x + _b.x, _a.y + _b.y, _a.z + _b.z, _a.w);
    }

    public static MyVectorX operator -(MyVectorX _a, MyVectorX _b)
    {
        return new MyVectorX(_a.x - _b.x, _a.y - _b.y, _a.z - _b.z, _a.w - _b.w);
    }

    public static MyVectorX operator *(MyVectorX _a, MyVectorX _b)
    {
        return new MyVectorX(_a.x *_b.x, _a.y * _b.y, _a.z * _b.z, _a.w * _b.w);
    }

    public static MyVectorX operator *(MyVectorX _a, Vector3 _b)
    {
        return new MyVectorX(_a.x * _b.x, _a.y * _b.y, _a.z * _b.z, 0.0f);
    }

    public static MyVectorX operator /(MyVectorX _a, float _b)
    {
        return new MyVectorX(_a.x / _b, _a.y / _b, _a.z / _b, _a.w / _b);
    }

    public static MyVectorX operator *(MyVectorX _a, float _b)
    {
        return new MyVectorX(_a.x * _b, _a.y * _b, _a.z * _b, _a.w * _b);
        
    }

    ///// <summary>
    ///// 旋转一个MyVectorX
    ///// </summary>
    ///// <param name="radian"></param>
    ///// <param name="AxisX"></param>
    ///// <param name="AxisY"></param>
    ///// <param name="AxisZ"></param>
    ///// <returns></returns>
    //public MyVectorX makeRotation(float radian, float AxisX, float AxisY, float AxisZ)
    //{
    //    MyVectorX ans = new MyVectorX();
    //    float norm;
    //    float c, s;

    //    norm = AxisX * AxisX + AxisY * AxisY + AxisZ * AxisZ;
    //    if (norm <= 0.0f) return ans;

    //    norm = 1.0f /  Mathf.Sqrt(norm);
    //    AxisX *= norm;
    //    AxisY *= norm;
    //    AxisZ *= norm;

    //    c = Mathf.Cos(0.5f * radian);
    //    s = Mathf.Sin(0.5f * radian);

    //    ans.w = c;
    //    ans.x = s * AxisX;
    //    ans.y = s * AxisY;
    //    ans.z = s * AxisZ;

    //    return ans;
    //}

    /// <summary>
    /// 水平距离
    /// </summary>
    /// <param name="_a"></param>
    /// <param name="_b"></param>
    /// <returns></returns>
    public static float distanceXZ(MyVectorX _a, MyVectorX _b)
    {
        return (float)Math.Sqrt((_a.x - _b.x) * (_a.x - _b.x) +(_a.z - _b.z) * (_a.z - _b.z));
    }

    public static float distanceXZ(Vector3 _a, Vector3 _b)
    {
        return (float)Math.Sqrt((_a.x - _b.x) * (_a.x - _b.x) + (_a.z - _b.z) * (_a.z - _b.z));
    }

    public static float distance(Vector3 _a, Vector3 _b)
    {
        return (float)Math.Sqrt((_a.x - _b.x) * (_a.x - _b.x) + (_a.z - _b.z) * (_a.z - _b.z) + (_a.y - _b.y) * (_a.y - _b.y));
    }

    public static float distance(MyVectorX _a, MyVectorX _b)
    {
        return (float)Math.Sqrt((_a.x - _b.x) * (_a.x - _b.x) + (_a.z - _b.z) * (_a.z - _b.z) + (_a.y - _b.y) * (_a.y - _b.y));
    }

    public float module3d()
    {
        return Mathf.Sqrt(x * x + y * y + z * z);
    }

    public float moduleXZ()
    {
        return Mathf.Sqrt(x * x + z * z);
    }

    public float simpleAdd()
    {
        return x + y + z + w;
    }

    public MyVectorX simple3dNormal()
    {
        MyVectorX res = new MyVectorX();
        if (x == 0.0f)
        {
            res.x = 0.0f;
        }
        else 
        {
            res.x = x / Math.Abs(x);
        }
        if (y == 0.0f)
        {
            res.y = 0.0f;
        }
        else
        {
            res.y = y / Math.Abs(y);
        }
        if (z == 0.0f)
        {
            res.z = 0.0f;
        }
        else
        {
            res.z = z / Math.Abs(z);
        }
        return res;
    }

    public float simple3dAdd()
    {
        return x + y + z;
    }

    public bool isZero()
    {
        if (x == 0.0f && y == 0.0f && z == 0.0f && w == 0.0f)
        {
            return true;
        }
        return false;
    }

    public bool is3dZero()
    {
        if (x == 0.0f && y == 0.0f && z == 0.0f)
        {
            return true;
        }
        return false;
    }

    public MyVectorX MathAbs()
    {
        return new MyVectorX(Mathf.Abs(x), Mathf.Abs(y), Mathf.Abs(z), Mathf.Abs(w));
    }

    /// <summary>
    /// 把对象初始化为_nmDt的整数倍
    /// </summary>
    /// <param name="_nmDt"></param>
    /// <returns></returns>
    public MyVectorX normalize(MyVectorX _nmDt)
    {
        MyVectorX res = new MyVectorX();
        if (_nmDt.x != 0.0f)
        {
            res.x = ((int)(res.x / _nmDt.x)) * _nmDt.x;
        }
        if (_nmDt.y != 0.0f)
        {
            res.y = ((int)(res.y / _nmDt.y)) * _nmDt.y;
        }
        if (_nmDt.z != 0.0f)
        {
            res.z = ((int)(res.z / _nmDt.z)) * _nmDt.z;
        }
        if (_nmDt.w != 0.0f)
        {
            res.w = ((int)(res.w / _nmDt.w)) * _nmDt.w;
        }
        return res;
    }

    /// <summary>
    /// 把对象初始化为_nmDt的整数倍
    /// </summary>
    /// <param name="_nmDt"></param>
    /// <returns></returns>
    public MyVectorX normalizeXZ(MyVectorX _nmDt)
    {
        MyVectorX res = new MyVectorX();
        if (_nmDt.x != 0.0f)
        {
            res.x = ((int)(x / _nmDt.x)) * _nmDt.x;
        }
        if (_nmDt.z != 0.0f)
        {
            res.z = ((int)(z / _nmDt.z)) * _nmDt.z;
        }
        return res;
    }

    public MyVectorX(MyVectorX _s)
    {
        if (_s != null)
        {
            x = _s.x;
            y = _s.y;
            z = _s.z;
            w = _s.w;
        }
    }
    
    public MyVectorX()
    {
    }

    public MyVectorX(float _x, float _y, float _z, float _w)
    {
        x = _x;
        y = _y;
        z = _z;
        w = _w;
    }

    public MyVectorX(float _x, float _y, float _z)
    {
        x = _x;
        y = _y;
        z = _z;
    }

    public MyVectorX(float _x, float _y)
    {
        x = _x;
        y = _y;
    }

    public MyVectorX(Vector2 _v)
    {
        x = _v.x;
        y = _v.y;
    }

    public MyVectorX(Vector3 _v)
    {
        x = _v.x;
        y = _v.y;
        z = _v.z;
    }

    public MyVectorX(Vector4 _v)
    {
        x = _v.x;
        y = _v.y;
        z = _v.z;
        w = _v.w;
    }

    public MyVectorX(Quaternion _q)
    {
        x = _q.x;
        y = _q.y;
        z = _q.z;
        w = _q.w;
    }

    public Vector2 toVector2()
    {
        return new Vector2(x, y);
    }

    public Vector3 toVector3()
    {
        return new Vector3(x, y, z);
    }

    public Vector4 toVector4()
    {
        return new Vector4(x, y, z, w);
    }

    public Quaternion toQuaternion()
    {
        return new Quaternion(x, y, z, w);
    }
}
