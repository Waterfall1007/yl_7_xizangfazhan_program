using System;
using System.Collections;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;
using UnityEngine;

public class NetWork_UDPManager : UnitySinglon<NetWork_UDPManager>
{
    public override void Awake()
    {
        base.Awake();
    }

    public int localPort =4545;
    public int sendPort = 1234;

    private Socket serversocket;
    private static UdpClient client;
    private EndPoint clientendpoint;
    private byte[] receiveData = new byte[1024];
    private Queue<byte[]> dataQueue = new Queue<byte[]>();

    protected void InitSocket() {

        serversocket = new Socket(AddressFamily.InterNetwork,SocketType.Dgram,ProtocolType.Udp);

        serversocket.Bind(new IPEndPoint(IPAddress.Any,localPort)) ;
        clientendpoint = new IPEndPoint(IPAddress.Any,0);

        serversocket.BeginReceiveFrom(receiveData,0,receiveData.Length,SocketFlags.None
            ,ref clientendpoint,new   System.AsyncCallback(ReceIveMessageToQueue),clientendpoint);
    }

    private void ReceIveMessageToQueue(IAsyncResult ar)
    {
        int recedata = serversocket.EndReceiveFrom(ar,ref clientendpoint);

        serversocket.BeginReceiveFrom(receiveData, 0, receiveData.Length, SocketFlags.None
            , ref clientendpoint, new System.AsyncCallback(ReceIveMessageToQueue), clientendpoint);
        if (recedata>0)
        {
            byte[] data = new byte[recedata];
            Buffer.BlockCopy(receiveData,0,data,0,recedata);
            dataQueue.Enqueue(data);

        }
    }
    /// <summary>
    /// È¡Êý¾Ý
    /// </summary>
    /// <returns></returns>
    public  byte[] DequeueData() {
        return dataQueue.Dequeue();
    }

    public int DequeueCount() {
        return dataQueue.Count;
    }

    public void SendMessage(IPEndPoint iPEndPoint,byte[] sendata) {
        client.Send(sendata,sendata.Length,iPEndPoint);
    }

    public void SendMessage(IPEndPoint iPEndPoint,string sendData) {
        byte[] senddada = System.Text.Encoding.UTF8.GetBytes(sendData);
        SendMessage(iPEndPoint, senddada);
    }

    public void Close() {
        if (serversocket!=null)
        {
            serversocket.Close();
        }
    }

    public void OnDestroy()
    {
        Close();
    }
}
