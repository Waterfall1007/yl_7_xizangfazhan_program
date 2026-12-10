using System.IO;
using System.Runtime.Serialization.Formatters.Binary;
using System.Runtime.Serialization;
using System;
using System.IO.Compression;

public class SaveLoadCtrl 
{
    public static byte[] ObjectToBytes(object obj)
    {
        using (MemoryStream ms = new MemoryStream())
        {
            IFormatter formatter = new BinaryFormatter();
            formatter.Serialize(ms, obj);
            return ms.GetBuffer();
        }
    }

   

    public static object BytesToObject(byte[] Bytes)
    {
        using (MemoryStream ms = new MemoryStream(Bytes))
        {
            IFormatter formatter = new BinaryFormatter();
            return formatter.Deserialize(ms);
        }
    }

    

    

    public static void SaveData<T>(T _pdt, string _path)
    {
        if (_pdt != null)
        {
            FileStream fs = new FileStream(_path, FileMode.OpenOrCreate);
            BinaryFormatter bf = new BinaryFormatter();
            bf.Serialize(fs, _pdt);
            fs.Close();
        }
    }

    public static T LoadData<T>(string path)
    {
        T dt = default(T);
        try
        {
            if (File.Exists(path))
            {
                FileStream fs = new FileStream(path, FileMode.Open);
                if (fs.Length != 0)
                {
                    BinaryFormatter bf = new BinaryFormatter();
                    dt = (T)bf.Deserialize(fs);
                }
                fs.Close();
            }
            return dt;
        }
        catch (Exception _ex)
        {
            return default(T);
        }
    }

    public static T Copy<T>(T RealObject)
    {
        using (Stream objectStream = new MemoryStream())
        {
            //利用 System.Runtime.Serialization序列化与反序列化完成引用对象的复制     
            IFormatter formatter = new BinaryFormatter();
            formatter.Serialize(objectStream, RealObject);
            objectStream.Seek(0, SeekOrigin.Begin);
            return (T)formatter.Deserialize(objectStream);
        }
    }
}
