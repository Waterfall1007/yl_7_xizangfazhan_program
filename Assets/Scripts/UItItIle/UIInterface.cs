using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public interface UIInterface
{
    void Show(System.Action action);
    void Close(System.Action action);
    /// <summary>
    /// Ô¤Áô
    /// </summary>
    void CallUIControler();
}
