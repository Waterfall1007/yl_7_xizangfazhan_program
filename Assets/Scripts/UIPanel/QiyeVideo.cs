using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Video;
using UnityEngine.UI;
public class QiyeVideo : MonoBehaviour
{
    string pathvideo = Application.streamingAssetsPath + "/" + "IntroductionToTheHomePage/video.mp4";
    string pathqiyejieshao = Application.streamingAssetsPath + "/" + "IntroductionToTheHomePage/Introduction.txt";
    public VideoPlayer videoPlayer;
    public AudioSource audioSource;
    public Button fangda;

    public Text qiye_text;
    void Start()
    {
        fangda.onClick.AddListener(()=> {
            FullScreenManager.Instance.Play(pathvideo);
        });
        PlayVideo();
        PlayQIyejieshao();
    }

    void PlayVideo() {
        videoPlayer.url = pathvideo;
        videoPlayer.isLooping = true;
        videoPlayer.Play();
        audioSource.volume = 0;
       // vLC.Open(pathvideo);
       // vLC.SetVolume((int)GameManager.SystemSettingAudioVolume);

    }
    void PlayQIyejieshao() {

        qiye_text.text = FileTool.Read(pathqiyejieshao);
    }
    
}
