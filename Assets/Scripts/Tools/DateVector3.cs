using Newtonsoft.Json.Linq;
using System;
using System.Collections.Generic;
using UnityEngine;


public class DateVector3
{
    public Vector3 vector3;

    public double? date;


    public JObject OBJ = null;

    public DateVector3(Vector3 inVector3, double? value, JObject _OBJ)
    {
        this.vector3 = new Vector3(inVector3.x, inVector3.y, inVector3.z);
        date = value;

        this.OBJ = _OBJ;
    }

    public DateVector3()
    {
    }
}