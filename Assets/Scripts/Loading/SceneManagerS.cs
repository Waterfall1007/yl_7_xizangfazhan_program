using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class SceneManagerS : MonoBehaviour
{

    public static SceneManagerS Instance;
    
    
    


    private void Awake()
    {
       
    }


    public LoadSceneProgressBar _ProgressBarController;

    private float targetValue;
    private AsyncOperation operation;
    private bool isInitSucceed = false;




    // Start is called before the first frame update
    void Start()
    {
        allowSceneActivationbool = false;
        if (Instance == null)
        {
            Instance = this;
        }
        
        //_ProgressBarController = GetComponent<LoadSceneProgressBar>();

        _ProgressBarController.SetProgress(0);

        Application.backgroundLoadingPriority = ThreadPriority.High;

    }

    public void ChangeScene(string sceneName)
    {
        if (string.IsNullOrEmpty(sceneName))
        {
            Debug.LogError("TargetScene is Empty!");
            return;
        }

        StartCoroutine(AsyncLoading(sceneName));
        isInitSucceed = true;
        _ProgressBarController.gameObject.SetActive(true);
        
    }

    void Update()
    {
        if (!isInitSucceed)
            return;

        targetValue += 0.0015f;

       // targetValue = operation.progress;


        if (targetValue >= 0.99f)
        {
            targetValue = 0.99f;
        }

        _ProgressBarController.SetProgress(targetValue);

        if ((int)(targetValue * 100) >= 90)
        {
            targetValue = 0.99f;
            allowSceneActivationway();//先直接跳转
            if (allowSceneActivationbool)
            {
                operation.allowSceneActivation = true;
                isInitSucceed = false;
            }
        }
    }
    bool allowSceneActivationbool;
    public  void allowSceneActivationway()
    {
        allowSceneActivationbool = true;
    }
    IEnumerator AsyncLoading(string targetScene)
    {
        yield return new WaitForEndOfFrame();

        operation = UnityEngine.SceneManagement.SceneManager.LoadSceneAsync(targetScene);
        operation.allowSceneActivation = false;

        yield return operation;
    }

    public void Quit()
    {
        Application.Quit();
    }

   
}
