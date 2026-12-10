using System.Collections.Generic;
/// <summary>
/// 用户数据
/// </summary>
public class UserInfoModel
{
    public LoginData loginData = new LoginData();

    /// <summary>
    /// 用户登录信息
    /// </summary>
    public class LoginData
    {
        /// <summary>
        /// 密码
        /// </summary>
        /// <value></value>
        public string passWord { get; set; }

        /// <summary>
        /// 账户
        /// </summary>
        /// <value></value>
        public string userName { get; set; }
    }


    //-------------------------------------------------


    /// <summary>
    /// 状态码
    /// </summary>
    public int status { get; set; }


    /// <summary>
    /// 消息
    /// </summary>
    public string message { get; set; }

    public loginaData data { get; set; }

    public class loginaData
    {
        /// <summary>
        /// 授权Token
        /// </summary>
        /// <value></value>
        public string author_token { get; set; }

        /// <summary>
        /// 站点地址
        /// </summary>
        public string siteId;

        /// <summary>
        /// 是否为用户
        /// </summary>
        public bool isAdmin;

        /// <summary>
        /// 用户名称
        /// </summary>
        public string username;

        /// <summary>
        /// 真是名称
        /// </summary>
        public string realname;

        /// <summary>
        /// 用户ID
        /// </summary>
        public string userId;

        /// <summary>
        /// 用户类型
        /// </summary>
        public int userType;

        /// <summary>
        /// 账号ID
        /// </summary>
        public string accountId;

        /// <summary>
        /// 站点名称
        /// </summary>
        public string siteName;

        /// <summary>
        /// LOGOUrl
        /// </summary>
        public string logoUrl;

        /// <summary>
        /// 用户图片
        /// </summary>
        public string userImage;

        /// <summary>
        /// 用户邮箱
        /// </summary>
        public string userEmail;

        /// <summary>
        /// 用户手机号
        /// </summary>
        public string userPhone;

        /// <summary>
        /// 用户最近一次状态
        /// </summary>
        public List<string> lastStatus = new List<string>();


        public string jwtAuth;

    }


    public bool ok { get; set; }

}
