using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Newtonsoft.Json.Linq;
public class Person_Jingxiashishigaikuang : MonoBehaviour
{
    Dictionary<string, JObject> keys;
    public Transform parent;
    public GameObject item_perfab;
    List<GameObject> games = new List<GameObject>();
  
    public void   GetData() {
        InitData();
        keys = DataManager.Instance.DevicesList_data[kDeviceIdentifier.SB_PersonSurveillance];
        int index = 0;
        foreach (var item in keys)
        {
            //在线才有下井时长
            if (item.Value.GetValue("isOnline").ToString()=="1")
            {
                index++;
                GameObject game = Instantiate(item_perfab, parent);
                game.SetActive(true);
                game.GetComponent<Person_Jingxiashishigaikuang_item>().GetData(index, item.Value);
                games.Add(game);
            }
        }
    }
   
    private void OnDestroy()
    {
        InitData();
           keys = null;
    }
    void InitData()
    {
        if (games.Count > 0)
        {
            for (int i = 0; i < games.Count; i++)
            {
                Destroy(games[i].gameObject);
            }
            games.Clear();
        }
    }
}
