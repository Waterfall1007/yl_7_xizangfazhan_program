using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class FullScreenManager : MonoBehaviour
{
    public static FullScreenManager Instance;
    public GameObject game;
    public VLCPlayerExample vLC;
    private void Awake()
    {
        Instance = this;
    }

    public void Play(string path)
    {
        Debug.LogError("FullScreenManager:"+path);
        vLC.Stop();
        if (!string.IsNullOrEmpty(path))
        {
            gameObject.transform.SetSiblingIndex(-1);
            game.SetActive(true);
            vLC.Open(path);
            vLC.SetVolume((int)GameManager.SystemSettingAudioVolume);
        }
    }

    public void Close() {
        vLC.Stop();

        game.SetActive(false);
    }
}
