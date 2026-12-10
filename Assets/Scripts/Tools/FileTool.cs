using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using System.IO;
using System.Text;

public class FileTool 
{
    public static string Read(string path) {
      return   File.ReadAllText(path);
    
    }

    public static void Write(string path,string data) {
        File.WriteAllText(path,data,System.Text.Encoding.UTF8);
    }
    public static string[] ReadCsv(string path) {
      string[] datad=  File.ReadAllLines(path, Encoding.GetEncoding(936));
        return datad;
        //让其他调用的方法处理每个单元数据
        // for (int i = 0; i < datad.Length; i++)
        // {
        //string line = datad[i];
        // string[] line_line = line.Split(',');
        //}

    }
}
