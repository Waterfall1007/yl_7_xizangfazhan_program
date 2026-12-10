using UnityEngine;

/// <summary>
/// Scrolls a long text node upward inside a masked viewport and loops.
/// Attach to the masked container; assign the text node as <see cref="content"/>.
/// The text node must use a top pivot (0.5, 1) so "anchoredPosition.y = 0" means
/// its first line sits at the top of the viewport.
/// </summary>
[RequireComponent(typeof(RectTransform))]
public class AutoScrollText : MonoBehaviour
{
    [Tooltip("The long text node that will move upward.")]
    public RectTransform content;

    [Tooltip("Scroll speed in pixels per second.")]
    public float speed = 30f;

    [Tooltip("Seconds to wait after the text has fully scrolled out, before restarting.")]
    public float pauseAtEnd = 1.5f;

    private float startY;
    private float textHeight;
    private float viewHeight;
    private float waited;
    private bool ready;

    private void Start()
    {
        Capture();
    }

    /// <summary>Re-read the text height (call after changing the text at runtime).</summary>
    public void Capture()
    {
        if (content == null)
        {
            ready = false;
            return;
        }

        startY = content.anchoredPosition.y;
        textHeight = content.rect.height;
        viewHeight = ((RectTransform)transform).rect.height;
        waited = 0f;
        ready = textHeight > viewHeight + 1f;
    }

    private void Update()
    {
        if (!ready || content == null)
            return;

        if (waited < pauseAtEnd)
        {
            waited += Time.deltaTime;
            return;
        }

        var p = content.anchoredPosition;
        p.y += speed * Time.deltaTime;
        content.anchoredPosition = p;

        // The text has left the viewport once its bottom edge passes the viewport top.
        if (p.y >= textHeight)
        {
            p.y = startY;
            content.anchoredPosition = p;
            waited = 0f;
            Capture();
        }
    }
}
