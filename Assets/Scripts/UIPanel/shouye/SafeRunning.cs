using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class SafeRunning : MonoBehaviour
{

    public Text year_text;
    // public Text mon_text;
    // public Text day_text;
    float refushtime = 6;
    BindableProperty<string> _year = new BindableProperty<string>("");
   // BindableProperty<string> _mon = new BindableProperty<string>("");
   // BindableProperty<string> _day = new BindableProperty<string>("");
    // Start is called before the first frame update
    void Start()
    {
        _year.AddListener(delegate ()
        {
            year_text.text = _year.data;
        });
       // _mon.AddListener(delegate ()
       // {
       //     mon_text.text = _mon.data;
       // });
       // _day.AddListener(delegate ()
       // {
       //     day_text.text = _day.data;
       // });

      
        // _year.data= GetTotalDays(int.Parse(Or.Split('*')[0]), int.Parse(Or.Split('*')[1]), int.Parse(Or.Split('*')[2])).ToString();

        StartCoroutine(RefushData());
    }
    IEnumerator RefushData() {

        while (true)
        {
            string[,] readXls = FileTools.ReadXlsToArr(Global.SystemDataFilePath, Global.SystemDataSheetName); //读取表格数据

            string Or = readXls[5, 1];
            _year.data = GetTotalDays(GetOldDays(Or)).ToString() ;
            yield return new WaitForSeconds(refushtime);
        }
    }
    DateTime GetOldDays(string data) {
        DateTime date;
        if (DateTime.TryParse(data,out date))
        {
            return date;
        }
        else
        {
            return date;
        }
    
    }
    private  int  GetTotalDays(DateTime olddate )
    {
        TimeSpan span = DateTime.Now.Subtract(olddate);
      return  span.Days + 1;
    }


}
