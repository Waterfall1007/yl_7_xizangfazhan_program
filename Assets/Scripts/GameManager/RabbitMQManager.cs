using RabbitMQ.Client;
using RabbitMQ.Client.Events;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

public class RabbitMQManager :UnitySinglon<RabbitMQManager>
{
    public override void Awake()
    {
        base.Awake();
    }
    string QueueName1 = "gate.data.acquisition.topic.queue";
    string HostName1 = "";
     string UserName1 = "admin";
     string Password1 = "admin!@#$123";

    string exchangeName = "gate.data.acquisition.topic.exchange";//交换机的名称
    string eventName = "gate.add";//路由键

    public ConnectionFactory factory;
    private IConnection connection;
    private IModel channel;
    private EventingBasicConsumer consumer;

    public Action<string> Msg_ac;
    private void Start()
    {
#if EditorTest

#else
HostName1=Global.HttpUrlMethod["RabbitMQ_ServerIP"];
        InitMQ();
#endif
    }

    void InitMQ()
    {
        factory = new ConnectionFactory()
        {
            HostName = HostName1,
            UserName = UserName1,
            Password = Password1
        };
        connection = factory.CreateConnection();
        channel = connection.CreateModel();
        
        channel.QueueDeclare(QueueName1,true,false,false,null);
        channel.QueueBind(QueueName1, exchangeName, eventName);
        consumer = new EventingBasicConsumer(channel);
        consumer.Received += OnReceived;

        channel.BasicConsume(QueueName1,true,consumer);
    }

    private void OnReceived(object sender, BasicDeliverEventArgs e)
    {
        byte[] data = e.Body;
        string message = Encoding.UTF8.GetString(data);
        Debug.LogError("RabbitMQManager消费:"+message);
        //得到消息应该加到显示ui的队列中

        if (Msg_ac!=null)
        {
            Msg_ac.Invoke(message);
        }
    }

    private void OnDestroy()
    {
#if EditorTest
#else
        channel.Close();
        connection.Close();
#endif
    }


}
