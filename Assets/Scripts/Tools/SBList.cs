using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class SBList : MonoBehaviour
{
    public List<GameObject> itemPanelList;

    public GameObject zanwushuju;

    public List<List<GameObject>> itemPanelList2;

    public List<string> itemIDList;
    public GameObject itemPanel;
    public GameObject Obj;
    public InputField IF;
    public Button But;
    public List<string> itemList;
    public static SBList Instance;
    public virtual void Awake()
    {
        Instance = this;
        itemPanel = transform.parent.parent.parent.parent.GetChild(0).gameObject;
        Obj = transform.parent.parent.parent.parent.parent.gameObject;
        IF = transform.parent.parent.parent.parent.parent.GetChild(1).GetComponent<InputField>();
        But = transform.parent.parent.parent.parent.parent.GetChild(2).GetComponent<Button>();
        itemPanelList = new List<GameObject>();



        itemPanelList2 = new List<List<GameObject>>();
}
    /// <summary>
    /// 一级赋值
    /// </summary>

    public void Init()
    {
        GameObject newItemPanel = Instantiate(itemPanel);
        newItemPanel.SetActive(true);
        itemPanelList.Add(newItemPanel);
        newItemPanel.GetComponent<ItemPanelBase>().SetBaseParent(this.transform);
        newItemPanel.transform.GetChild(0).GetComponent<Button>().enabled = false;
        newItemPanel.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(""));
        newItemPanel.name = "";

        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel.GetComponent<RectTransform>());
    }
    public void Init(string Name)
    {
        GameObject newItemPanel = Instantiate(itemPanel);
        newItemPanel.SetActive(true);
        itemPanelList.Add(newItemPanel);

        itemPanelList2.Add(new List<GameObject>());

        newItemPanel.GetComponent<ItemPanelBase>().SetBaseParent(this.transform);
        newItemPanel.transform.GetChild(0).GetComponent<Button>().enabled = false;
        newItemPanel.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
        newItemPanel.name = Name;

        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel.GetComponent<RectTransform>());
    }
    public void Init(string Name,bool isTitle)
    {
        GameObject newItemPanel = Instantiate(itemPanel);
        newItemPanel.SetActive(true);
        itemPanelList.Add(newItemPanel);

        itemPanelList2.Add(new List<GameObject>());

        newItemPanel.GetComponent<ItemPanelBase>().SetBaseParent(this.transform);
        newItemPanel.transform.GetChild(0).GetComponent<Button>().enabled = false;
        newItemPanel.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
        newItemPanel.name = Name;
        newItemPanel.GetComponent<ItemPanelBase>().isTitle=isTitle;
        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel.GetComponent<RectTransform>());
    }

    /// <summary>
    /// 二级赋值
    /// </summary>
    /// <param name="nume">角标0-</param>
    /// <param name="str">值</param>
    public GameObject Init(int nume, string Name)
    {
        if (nume == 0)
        {
            itemList.Add(Name);
        }
        GameObject newItemPanel5 = Instantiate(itemPanel);
        newItemPanel5.SetActive(true);
        itemPanelList.Add(newItemPanel5);
        List<GameObject> PanelList = new List<GameObject>();
        PanelList.Add(newItemPanel5);
        itemPanelList2[nume].Add(newItemPanel5);
        

        newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList[nume].GetComponent<ItemPanelBase>());
        newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
        newItemPanel5.GetComponent<ItemPanelBase>().CloseChild();
        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
        return newItemPanel5;
    }
    public GameObject Init(int nume, string Name,bool isTitle)
    {
        if (nume == 0)
        {
            itemList.Add(Name);
        }
        GameObject newItemPanel5 = Instantiate(itemPanel);
        newItemPanel5.SetActive(true);
        itemPanelList.Add(newItemPanel5);
        List<GameObject> PanelList = new List<GameObject>();
        PanelList.Add(newItemPanel5);
        itemPanelList2[nume].Add(newItemPanel5);


        newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList[nume].GetComponent<ItemPanelBase>());
        newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
        newItemPanel5.GetComponent<ItemPanelBase>().CloseChild();
        newItemPanel5.GetComponent<ItemPanelBase>().isTitle = isTitle;
        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
        return newItemPanel5;
    }
    public GameObject Init(int nume, string Name,string devices)
    {
        if (nume == 0)
        {
            itemList.Add(Name);
        }
        GameObject newItemPanel5 = Instantiate(itemPanel);
        newItemPanel5.SetActive(true);
        itemPanelList.Add(newItemPanel5);
        List<GameObject> PanelList = new List<GameObject>();
        PanelList.Add(newItemPanel5);
        itemPanelList2[nume].Add(newItemPanel5);


        newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList[nume].GetComponent<ItemPanelBase>());
        newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
        newItemPanel5.GetComponent<ItemPanelBase>().CloseChild();
        newItemPanel5.GetComponent<ItemPanel>().Devices = devices;
        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
        return newItemPanel5;
    }
    /// <summary>
    /// 三级赋值
    /// </summary>
    /// <param name="nume">角标0-</param>
    /// <param name="str">值</param>
    public GameObject Init(int nume, int nume1, string Name)
    {
        GameObject newItemPanel5 = Instantiate(itemPanel);
        newItemPanel5.SetActive(true);
        itemPanelList.Add(newItemPanel5);

        newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList2[nume][nume1].GetComponent<ItemPanelBase>());
        newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
        newItemPanel5.GetComponent<ItemPanelBase>().CloseChild();
        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
        return newItemPanel5;
    }
    public GameObject Init(int nume, int nume1, string Name,string Devices)
    {
        GameObject newItemPanel5 = Instantiate(itemPanel);
        newItemPanel5.SetActive(true);
        itemPanelList.Add(newItemPanel5);

        newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList2[nume][nume1].GetComponent<ItemPanelBase>());
        newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
        newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
        newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
        newItemPanel5.GetComponent<ItemPanelBase>().CloseChild();
        newItemPanel5.GetComponent<ItemPanel>().Devices = Devices;
        LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
        return newItemPanel5;
    }
    public GameObject Init(int nume, string Name, string ID, kDeviceIdentifier KID)
    {
        if (!itemIDList.Contains(ID))
        {
            if (nume == 0)
            {
                itemList.Add(Name);
            }
            GameObject newItemPanel5 = Instantiate(itemPanel);
            newItemPanel5.SetActive(true);
            itemPanelList.Add(newItemPanel5);
            newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList[nume].GetComponent<ItemPanelBase>());
            newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
            newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
            newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
            newItemPanel5.GetComponent<ItemPanelBase>().CloseChild();
            newItemPanel5.GetComponent<ItemPanel>().KID = KID;
            newItemPanel5.GetComponent<ItemPanel>().Devices = ID;
            itemIDList.Add(ID);
            LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
            return newItemPanel5;
        }
        return null;
    }





    public GameObject Init1(int nume, string Name)
    {
        
          
            GameObject newItemPanel5 = Instantiate(itemPanel);
        newItemPanel5.SetActive(true);
        itemPanelList.Add(newItemPanel5);
            newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList[nume].GetComponent<ItemPanelBase>());
            newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
            newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
            newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
            newItemPanel5.GetComponent<ItemPanelBase>().CloseChild();
            
          
            LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
            return newItemPanel5;
        
        
    }
    /// <summary>
    /// 三级赋值
    /// </summary>
    /// <param name="nume">角标0-</param>
    /// <param Data="什么车">值</param>
    ///  /// <param str="名称">值</param>
    ///  /// <param Obj="ID">值</param>
    public GameObject Init(string Data, string Name, string ID, kDeviceIdentifier KID)
    {
        if (!itemIDList.Contains(ID))
        {
            GameObject newItemPanel5 = Instantiate(itemPanel);
            newItemPanel5.SetActive(true);
            itemPanelList.Add(newItemPanel5);
            for (int i = 0; i < itemList.Count; i++)
            {
                if (Data == itemList[i])
                {
                    newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList[i + 1].GetComponent<ItemPanelBase>());
                    newItemPanel5.GetComponent<ItemPanel>().Car = Data;
                    break;
                }
                else if (Data == itemList[i])
                {
                    newItemPanel5.GetComponent<ItemPanelBase>().SetItemParent(itemPanelList[i + 1].GetComponent<ItemPanelBase>());
                    break;
                }

            }
            newItemPanel5.GetComponent<RectTransform>().localScale = Vector3.one;
            newItemPanel5.GetComponent<ItemPanelBase>().SetToggleGroup(this.gameObject);
            newItemPanel5.GetComponent<ItemPanelBase>().InitPanelContent(new ItemBean(Name));
            newItemPanel5.GetComponent<ItemPanel>().Devices = ID;
            itemIDList.Add(ID);
            newItemPanel5.GetComponent<ItemPanel>().KID = KID;
            LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.GetComponent<RectTransform>());
            LayoutRebuilder.ForceRebuildLayoutImmediate(newItemPanel5.transform.parent.GetComponent<RectTransform>());
            return newItemPanel5;
        }
        return null;
    }




    /// <summary>
    /// 清空列表()
    /// </summary>
    public void DestroyClose(int index=0)
    {
        if (itemPanelList.Count <= index) return;//除了一级大标题的个数
        for (int i = index; i < itemPanelList.Count; i++)
        {
            DestroyImmediate(itemPanelList[i].gameObject);
        }
        itemPanelList.Clear();
        itemIDList.Clear();
        itemList.Clear();
        itemPanelList2.Clear();
    }


}
