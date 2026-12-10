using Newtonsoft.Json.Linq;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Person_History_List : MonoBehaviour
{
    public GameObject item;
    public Transform parents;
    public List<GameObject> gameObjects = new List<GameObject>();
    public void GetList(JArray array) {
        DestoryAll();
        for (int i = 0; i < array.Count; i++)
        {
            JObject items= array[i] as JObject;
            GameObject game= Instantiate(item, parents);
            game.SetActive(true);
            game.GetComponent<Person_History_List_item>().GetData(i+1,items);
            gameObjects.Add(game);
        }
    }
    public void DestoryAll() {

        for (int i = 0; i < gameObjects.Count; i++)
        {
            Destroy(gameObjects[i].gameObject);
        }
    }
    private void OnDisable()
    {
        DestoryAll();
    }
}
