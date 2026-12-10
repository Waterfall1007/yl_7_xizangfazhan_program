using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class UnitySinglon<T> : MonoBehaviour where T : Component
{
    private static T _Instance = null;
    
    public static T Instance
    {
        get
        {
           if (_Instance == null)
           {
               _Instance = FindObjectOfType(typeof(T)) as T;
               if (_Instance == null)
               {
                   GameObject game = new GameObject();
                   _Instance = (T)game.AddComponent(typeof(T));
                   game.hideFlags = HideFlags.DontSave;
                   game.name = typeof(T).Name;
               }
           }
            return _Instance;
        }
    }
    public virtual void Awake()
    {
        DontDestroyOnLoad(this.gameObject);
         if (_Instance == null)
         {
             _Instance = this as T;
         }
         else
         {
             GameObject.Destroy(this.gameObject);
         }
        
    }
}