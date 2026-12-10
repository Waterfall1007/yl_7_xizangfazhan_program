using System;
using System.Collections.Generic;
using UnityEngine;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Collections;
using UnityEngine.UI;
namespace Assets.Scripts.Tools
{
    class PlaygifManager :MonoBehaviour
    {
        public static PlaygifManager Instance;
        private void Awake()
        {
            Instance = this;
        }
        string gifpath = Application.streamingAssetsPath + "/test.gif";
        List<Texture2D> tex2dlist;
        public int fps=30;
        float time = 0;
        public UnityEngine.UI.Image im;
        public Button close_bt;
        private void Start()
        {
             System.Drawing.Image image = System.Drawing.Image.FromFile(gifpath);
             tex2dlist = Mygif(image);
             StartCoroutine(PlayGifMethod(tex2dlist));
            close_bt.onClick.AddListener(CloseGif);
        }

        public void ShowGif(string gifpath) {
             transform.SetSiblingIndex(-1);
             im.enabled = true;
             System.Drawing.Image image = System.Drawing.Image.FromFile(gifpath);
             tex2dlist = Mygif(image);
             StartCoroutine(PlayGifMethod(tex2dlist));
        }
        public void CloseGif() {
            im.enabled = false;
        }
        void DownloadGif() {

            NetworkManager.Instance.DownLoadFile("",null);
        }
        IEnumerator PlayGifMethod(List<Texture2D> tex2dlist) {
            while (true)
            {
                if (tex2dlist.Count > 0)
                {
                    time += Time.deltaTime;
                    int index = (int)(time * fps) % tex2dlist.Count;
                    if (im != null)
                    {
                        im.sprite = Sprite.Create(tex2dlist[index], new Rect(0, 0, tex2dlist[index].width, tex2dlist[index].height), new Vector2(0.5f, 0.5f));
                    }

                }
                yield return null;
            }
        }

        public List<Texture2D> Mygif(System.Drawing.Image image) {

            List<Texture2D> tex = new List<Texture2D>();
            if (image!=null)
            {
                FrameDimension frame = new FrameDimension(image.FrameDimensionsList[0]);
                int framecount = image.GetFrameCount(frame);
                for (int i = 0; i < framecount; i++)
                {
                    image.SelectActiveFrame(frame,i);
                    Bitmap frameBitmap = new Bitmap(image.Width,image.Height);

                    using (System.Drawing.Graphics graph=System.Drawing.Graphics.FromImage(frameBitmap))
                    {
                        graph.DrawImage(image,Point.Empty);
                    }
                    Texture2D frame2d = new Texture2D(frameBitmap.Width, frameBitmap.Height, TextureFormat.ARGB32, true);
                    frame2d.LoadImage(Bitmap2Byte(frameBitmap));
                    tex.Add(frame2d);
                }
            }
            return tex;
        }

        public static byte[] Bitmap2Byte(Bitmap bitmap)
        {
            using (MemoryStream stream = new MemoryStream())
            {
                bitmap.Save(stream, ImageFormat.Jpeg);
                byte[] data = new byte[stream.Length];
                stream.Seek(0, SeekOrigin.Begin);
                stream.Read(data, 0, Convert.ToInt32(stream.Length));
                return data;
            }
        
        }
    }
}
