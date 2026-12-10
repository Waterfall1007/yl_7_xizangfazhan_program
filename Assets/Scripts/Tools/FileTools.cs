using System;
using System.Collections;
using System.Collections.Generic;
using System.Data;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using NPOI.HSSF.UserModel;
using NPOI.SS.UserModel;
using UnityEngine;
using UnityEngine.Networking;

public class FileTools : MonoBehaviour
{

    public static string ReadFileNoEncr(string _path)
    {
        string data = "";


        data = File.ReadAllText(_path);

        return data;
    }



    /// <summary>
    /// 保存配置文件
    /// </summary>
    /// <param name="_path">文件地址（包含文件名）</param>
    /// <param name="data">配置数据</param>
    /// <returns></returns>
    public static bool SaveConfigFile(string _path, string data)
    {
        string base64data = Base64Encode(data);//64加密

        string md5data = Encrypt(base64data);//md5加密

        string content = md5data;

        FileInfo fi = new FileInfo(_path);

        if (fi.Exists)
        {
            //二进制文件流信息
            BinaryWriter bw = new BinaryWriter(new FileStream(_path, FileMode.Open));

            bw.Write(content);

//            Debug.Log("文件写入成功！\n");

            bw.Flush();

            bw.Close();

            bw.Dispose();
        }
        else
        {
            //二进制文件流信息
            BinaryWriter bw = new BinaryWriter(new FileStream(_path, FileMode.Create));

            bw.Write(content);

            bw.Flush();

            bw.Close();

            bw.Dispose();

            Debug.Log("文件创建成功！\n");
        }


        return true;
    }

    public static string ReadConfigFile(string _path)
    {
        string data = "";

        FileInfo fi = new FileInfo(_path);

        if (fi.Exists)
        {
            //二进制文件流信息
            BinaryReader br = new BinaryReader(new FileStream(_path, FileMode.Open));

            data = br.ReadString();

            br.Close();

            br.Dispose();
        }
        else
        {
            Debug.LogError("配置文件不存在！");
        }

        string md5data = Decrypt(data);//md5解密

        string base64data = Base64Decode(md5data);//64解密

        return base64data;
    }

    public static string Base64Decode(string str)
    {
        byte[] bytes = Convert.FromBase64String(str);
        bytes = Convert.FromBase64String(Encoding.Default.GetString(bytes));
        return Encoding.Default.GetString(bytes);
    }

    public static string Base64Encode(string str)
    {
        string go = Convert.ToBase64String(Encoding.Default.GetBytes(str));
        return Convert.ToBase64String(Encoding.Default.GetBytes(go));
    }

    /// <summary>
    /// 加密  返回加密后的结果
    /// </summary>
    /// <param name="toE">需要加密的数据内容</param>
    /// <returns></returns>
    private static string Encrypt(string toE)
    {
        RijndaelManaged rDel = new RijndaelManaged();
        rDel.Key = Global.MD5KeyArray;
        rDel.Mode = CipherMode.ECB;
        rDel.Padding = PaddingMode.PKCS7;
        ICryptoTransform cTransform = rDel.CreateEncryptor();

        byte[] toEncryptArray = UTF8Encoding.UTF8.GetBytes(toE);
        byte[] resultArray = cTransform.TransformFinalBlock(toEncryptArray, 0, toEncryptArray.Length);

        return Convert.ToBase64String(resultArray, 0, resultArray.Length);
    }

    /// <summary>
    /// 解密  返回解密后的结果
    /// </summary>
    /// <param name="toD">加密的数据内容</param>
    /// <returns></returns>
    private static string Decrypt(string toD)
    {
        RijndaelManaged rDel = new RijndaelManaged();
        rDel.Key = Global.MD5KeyArray;
        rDel.Mode = CipherMode.ECB;
        rDel.Padding = PaddingMode.PKCS7;
        ICryptoTransform cTransform = rDel.CreateDecryptor();

        byte[] toEncryptArray = Convert.FromBase64String(toD);
        byte[] resultArray = cTransform.TransformFinalBlock(toEncryptArray, 0, toEncryptArray.Length);

        return UTF8Encoding.UTF8.GetString(resultArray);
    }


    #region 002----------------------读取xls文件 转化成数组

    /// <summary>
    /// 读取xls文件  将之转化成二维数组
    /// 读取<key value>格式的表格文件 只读取两列
    /// </summary>
    /// <param name="xlsFilePath">文件路径 </param>
    /// <param name="SheetName">表名字</param>
    /// <returns></returns>
    public static string[,] ReadXlsToArr(string xlsFilePath, string SheetName)
    {
        
        string[,] resutArray = null;

        //1_读取 excel文件 为 HSSFWorkbook
        HSSFWorkbook tempBook;
        using (FileStream fileStream = new FileStream(@xlsFilePath
            , FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
        {
            tempBook = new HSSFWorkbook(fileStream);
        }//块引用  自动关闭文件

        
        //2_筛选需要的表
        ISheet sheet_Read = tempBook.GetSheet(SheetName); //查找带有工作表名称的工作表   筛选出对应的文件表

        //Debug.Log(sheet_Read.LastRowNum);
        
        if (sheet_Read == null || sheet_Read.LastRowNum <= 0)
        {
            Debug.Log("未加载到有效表格文件");
            return null;
        }
        
       
        
        resutArray=new string[sheet_Read.LastRowNum+1,2];//x行 2列  //因为4行表格的lastRowNum是三 所以加1

        //3_遍历所有的行 保存数据
        for (int row = 0; row <= sheet_Read.LastRowNum; row++) //遍历所有行
        {
            IRow Row_Reader = sheet_Read.GetRow(row);
            
          
           
            
            if(Row_Reader == null || Row_Reader.GetCell(0)==null
                               || Row_Reader.GetCell(1)==null)
                continue;
            
            
            resutArray[row, 0] = Row_Reader.GetCell(0).ToString();//将一行的数据(两列)保存到字典
            resutArray[row, 1] = Row_Reader.GetCell(1).ToString();

             
            
        }

        return resutArray;
    }

    /// <summary>
    /// 读取xls文件  将之转化成二维数组
    /// 读取<key value>格式的表格文件 只读取两列
    /// </summary>
    /// <param name="xlsFilePath">文件路径 </param>
    /// <param name="SheetName">表名字</param>
    /// <returns></returns>
    public static string[,] ReadXlsToArrS(string xlsFilePath, string SheetName,int GS)
    {

        string[,] resutArray = null;

        //1_读取 excel文件 为 HSSFWorkbook
        HSSFWorkbook tempBook;
        using (FileStream fileStream = new FileStream(@xlsFilePath
            , FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
        {
            tempBook = new HSSFWorkbook(fileStream);
        }//块引用  自动关闭文件


        //2_筛选需要的表
        ISheet sheet_Read = tempBook.GetSheet(SheetName); //查找带有工作表名称的工作表   筛选出对应的文件表

        //Debug.Log(sheet_Read.LastRowNum);

        if (sheet_Read == null || sheet_Read.LastRowNum <= 0)
        {
            Debug.Log("未加载到有效表格文件");
            return null;
        }



        resutArray = new string[sheet_Read.LastRowNum + 1, GS];//x行 2列  //因为4行表格的lastRowNum是三 所以加1

        //3_遍历所有的行 保存数据
        for (int row = 0; row <= sheet_Read.LastRowNum; row++) //遍历所有行
        {
            IRow Row_Reader = sheet_Read.GetRow(row);




            if (Row_Reader == null || Row_Reader.GetCell(0) == null
                               || Row_Reader.GetCell(1) == null)
                continue;

            for (int i = 0; i < GS; i++)
            {
                resutArray[row, i] = Row_Reader.GetCell(i).ToString();//将一行的数据(两列)保存到字典
              
            }
        }

        return resutArray;
    }
    #endregion


    #region 003-----------------------xls表格文件写入二维数组数据

    /// <summary>
    /// xls表格文件写入<字符串,字符串>字典数据
    /// </summary>
    /// <param name="filePath">文件路径</param>
    /// <param name="sheetName">表名字</param>
    /// <returns></returns>
    public static bool WriteDicToXls(string filePath, string sheetName, string[,] sheetDataArr)
    {
        bool result = false;
        FileStream fs = null;

        //1_判断如果无数据 直接退出函数
        if (sheetDataArr == null || sheetDataArr.Length < 1)
        {
            Debug.Log("空表或空对象 无法写入数据");
            return true;
        }

        //2_创建一个表
        IWorkbook workbook = new HSSFWorkbook();
        ISheet sheet = workbook.CreateSheet(sheetName); //创建一个名称为sheetName的表


        //3_写入数据
        
        for (int i = 0; i < sheetDataArr.GetLength(0); i++)//遍历所有行
        {
            IRow row = sheet.CreateRow(i); //创建第index行
            row.CreateCell(0).SetCellValue(sheetDataArr[i,0]); //将第index行的第0个格子存放key
            row.CreateCell(1).SetCellValue(sheetDataArr[i,1]); //将第index行的第1个格子存放key
        }

        Debug.Log (@filePath);
        using (fs = File.OpenWrite(@filePath))//块引用  不用关闭文件
        {
            workbook.Write(fs); //向打开的这个xls文件中写入数据  
            result = true;
        }


        return result;
    }

    #endregion
    

    #region 004-----------------------xls表格文件写入字典数据

    /// <summary>
    /// xls表格文件写入<字符串,字符串>字典数据
    /// </summary>
    /// /// 　3、POI读取Excel有两种格式一个是HSSF，另一个是XSSF。 HSSF和XSSF的区别如下： 
    ///    HSSF is the POI Project's pure Java implementation of the Excel '97(-2007) file format. 
    ///    XSSF is the POI Project's pure Java implementation of the Excel 2007 OOXML (.xlsx) file format. 
    ///    即：HSSF适用2007以前的版本,XSSF适用2007版本及其以上的。
    /// <param name="filePath">文件路径</param>
    /// <param name="sheetName">表名字</param>
    /// <returns></returns>
    public static bool WriteDicToXls(string filePath, string sheetName, Dictionary<string, string> sheetDataDic)
    {
        bool result = false;
        FileStream fs = null;

        //1_判断如果无数据 直接退出函数
        if (sheetDataDic == null || sheetDataDic.Count < 1)
        {
            Debug.Log("空表或空对象 无法写入数据");
            return true;
        }

        //2_创建一个表
        IWorkbook workbook = new HSSFWorkbook();
        ISheet sheet = workbook.CreateSheet(sheetName); //创建一个名称为sheetName的表


        //3_写入数据
        int index = 0;//表格的1行索引  字典内容的计数器
        foreach (KeyValuePair<string, string> keyValuePair in sheetDataDic) //遍历所有行
        {
            IRow row = sheet.CreateRow(index); //创建第index行
            row.CreateCell(0).SetCellValue(keyValuePair.Key); //将第index行的第0个格子存放key
            row.CreateCell(1).SetCellValue(keyValuePair.Value); //将第index行的第1个格子存放key
            index++;
        }


        using (fs = File.OpenWrite(@filePath))//块引用  不用关闭文件
        {
            workbook.Write(fs); //向打开的这个xls文件中写入数据  
            result = true;
        }


        return result;
    }

    #endregion


    #region 005-------------------------读取StreamingAssets中的文本文件
    
    /// <summary>
    ///读取StreamingAssets中的文件 
    /// </summary>
    /// <param name="path">StreamingAssets下的文件路径</param>
    /// <returns>读取到的字符串</returns>
    public static string GetTextForStreamingAssets(string path)
    {
        string localPath = "";
        if (Application.platform == RuntimePlatform.Android)
        {
            localPath = Application.streamingAssetsPath + "/" + path;
        }
        else
        {
            localPath = "file:///" + Application.streamingAssetsPath + "/" + path;
        }

        WWW www = new WWW(localPath);

        if (www.error != null)
        {
            Debug.LogError("error while reading files : " + localPath);
            return ""; //读取文件出错
        }
        while (!www.isDone) { }
       // Debug.Log("File content :  " + www.text);//www下面还有获取字节数组的属性
        return www.text;
    }

    
    /// <summary>
    ///读取StreamingAssets中的文件 
    /// </summary>
    /// <param name="path">StreamingAssets下的文件路径</param>
    /// <returns>读取到的字符串</returns>
    public static void GetTextForStreamingAssets(string path , Action<string> onback)
    {
        string localPath = "";
        if (Application.platform == RuntimePlatform.Android)
        {
            localPath = Application.streamingAssetsPath + "/" + path;
        }
        else
        {
            localPath = "file:///" + Application.streamingAssetsPath + "/" + path;
        }

        WWW www = new WWW(localPath);

        if (www.error != null)
        {
            Debug.LogError("error while reading files : " + localPath);
            //读取文件出错
        }
        while (!www.isDone) { }
        Debug.Log("File content :  " + www.text);//www下面还有获取字节数组的属性
        if (onback != null)
        {
            onback.Invoke(www.text);
            Debug.Log($"打印本地文件加载的数据: {www.text}");
        }
        else
        {
            Debug.LogError($"回调函数为空 !!!");
        }
       
    }
    
    #endregion
    
    
    #region 005-------------------------读取StreamingAssets中的贴图文件
    
    /// <summary>
    ///读取StreamingAssets中的图片文件 
    /// </summary>
    /// <param name="path">StreamingAssets下的文件路径</param>
    /// <returns>读取到的字符串</returns>
    public static Texture GetTextureForStreamingAssets(string path)
    {
        string localPath = "";
        if (Application.platform == RuntimePlatform.Android)
        {
            localPath = Application.streamingAssetsPath + "/" + path;
        }
        else
        {
            localPath = "file:///" + Application.streamingAssetsPath + "/" + path;
        }

        WWW www = new WWW(localPath);

        if (www.error != null)
        {
            Debug.LogError("error while reading files : " + localPath);
            return null; //读取文件出错
        }
        while (!www.isDone) { }
        
        return www.texture;
    }



   
    
    
    #endregion

    
    
    
    
    
    
  
   
}