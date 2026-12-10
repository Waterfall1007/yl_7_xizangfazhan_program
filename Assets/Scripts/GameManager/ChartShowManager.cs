using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
public class ChartShowManager : MonoBehaviour
{
    public static ChartShowManager Instance;
    public GameObject mask;
    public GameObject bg;

    private GameObject game1;
    public Button close_bt;
    private void Awake()
    {
        Instance = this;
    }
    private void Start()
    {
        close_bt.onClick.AddListener(ChartClose);
    }
    public void ChartShow(GameObject game) {
        transform.SetSiblingIndex(-1);
        mask.SetActive(true);

        game1 = Instantiate(game, bg.transform);

        game1.transform.localPosition = Vector3.zero;
        game1.transform.SetSiblingIndex(0);
        RectTransform rect=(RectTransform) game1.transform;
        //rect.localScale = new Vector3(2,2,2);
        rect.sizeDelta = new Vector2(1150,700);
    }
    public void ChartClose() {
        if (mask.activeSelf) mask.SetActive(false);
        if (game1 != null) Destroy(game1);
    }
    
}
