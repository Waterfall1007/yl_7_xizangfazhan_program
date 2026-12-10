using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
using UnityEngine.UI;
public class Envkanban_panel_item : MonoBehaviour
{
    public GameObject item;
    public Transform paernts;

    public Text name_;
    public void GetData(JArray array,string name_s) {
        name_.text = name_s;
        for (int i = 0; i < array.Count; i++)
        {
            JObject keys= array[i] as JObject;
           GameObject game= Instantiate(item,paernts);
            game.SetActive(true);
            game.GetComponent<Envkanban_panel_item_item>().Getdata(keys);
        }
    }
}
