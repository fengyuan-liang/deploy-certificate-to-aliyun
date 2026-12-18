# Deploy Certificate to Aliyun

每两个月自动部署泛解析证书到阿里云 CDN 上

## ✨ 功能特点

- 🔄 自动续期 Let's Encrypt 泛域名证书
- ☁️ 自动部署到阿里云 CDN
- ⏰ 每两个月自动运行一次
- 📧 证书过期邮件提醒
- 🔒 使用 GitHub Secrets 保护敏感信息

## 🚀 如何使用

### 第一步：Fork 项目仓库

1. 打开本项目的 GitHub 仓库页面
2. 点击页面右上角的 **"Fork"** 按钮
3. 这会在您的 GitHub 账户下创建一个完整的副本

### 第二步：配置阿里云访问密钥（AK/SK）

1. 登录[阿里云控制台](https://homenew.console.aliyun.com/)，在 **访问控制 (RAM)** 创建专用用户。
2. 为用户创建并绑定以下自定义权限策略。将示例账号 ID `1234567890123456`、`example.com` 和 CDN 域名替换为实际值。每个 DNS 托管主域和 CDN 加速域名均需列出对应资源。
3. 为该用户创建 AccessKey，并将 AK/SK 保存到 GitHub Actions Secrets。

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "alidns:DescribeDomainRecords",
        "alidns:AddDomainRecord",
        "alidns:DeleteDomainRecord"
      ],
      "Resource": ["acs:alidns::1234567890123456:domain/example.com"]
    },
    {
      "Effect": "Allow",
      "Action": ["cdn:SetCdnDomainSSLCertificate"],
      "Resource": [
        "acs:cdn:*:1234567890123456:domain/example.com",
        "acs:cdn:*:1234567890123456:domain/cdn.example.com"
      ]
    }
  ]
}
```

DNS 权限用于 acme.sh 的 DNS-01 TXT 记录查询、创建和清理。CDN 权限用于上传并更新指定域名的 HTTPS 证书。域名资源使用实际加速域名，DNS 资源使用解析托管的主域。此工作流直接上传证书内容，无需数字证书服务的全量权限。DNS 权限覆盖所列主域下的解析记录，请仅填写需要签发的主域。

参考 [DNS 授权文档](https://help.aliyun.com/zh/dns/api-alidns-2015-01-09-adddomainrecord) 和 [CDN 证书接口授权文档](https://help.aliyun.com/zh/cdn/developer-reference/api-cdn-2018-05-10-setcdndomainsslcertificate/)。

### 第三步：在 GitHub 仓库中设置秘密变量

1. 进入您 **Fork 出来的仓库** 的页面
2. 点击顶部的 **"Settings"** 选项卡
3. 在左侧边栏中找到 **"Secrets and variables" → "Actions"**
4. 点击 **"New repository secret"** 按钮，逐个添加以下秘密变量：

| 变量名                     | 说明                                                  | 示例值                         |
| :------------------------- | :---------------------------------------------------- | :----------------------------- |
| `ALIYUN_ACCESS_KEY_ID`     | 阿里云 AccessKey ID                                   | `LTAI5txxxxxxxxxxxxx`          |
| `ALIYUN_ACCESS_KEY_SECRET` | 阿里云 AccessKey Secret                               | `h6J9Zxxxxxxxxxxxxxxxxxxxx`    |
| `DOMAINS`                  | 主域名，多个用**英文逗号**隔开                        | `example.com,test.org`         |
| `ALIYUN_CDN_DOMAINS`       | CDN 域名，与 DOMAINS 顺序对应，多个用**英文逗号**隔开 | `cdn.example.com,img.test.org` |
| `EMAIL`                    | 接收通知的邮箱地址                                    | `your-email@example.com`       |

### 第四步：触发工作流运行

1. 在您 Fork 的仓库页面，点击 **"Code"** 选项卡
2. 找到任何一个文件（比如 `README.md`）并点击编辑按钮（铅笔图标）
3. 随意做一些无意义的修改，比如在末尾加个空格或换行
4. 填写提交信息（如 `Trigger first run`），然后点击 **"Commit changes"**

### 第五步：查看执行结果

1. 提交完成后，点击仓库顶部的 **"Actions"** 选项卡
2. 查看工作流运行状态和详细日志
3. 如果所有配置正确，工作流会显示绿色的对勾（✅），表示执行成功
4. 登录 [阿里云 CDN 控制台](https://cdn.console.aliyun.com/)，检查证书是否已更新

## ⚠️ 重要注意事项

- **安全性**：阿里云 AK/SK 是非常敏感的凭证，务必通过 **Secrets** 的方式配置，绝不要直接写在代码文件里
- **域名对应关系**：`DOMAINS` 和 `ALIYUN_CDN_DOMAINS` 的顺序必须严格对应，否则会导致证书部署到错误的 CDN 域名上
- **分隔符**：多个域名之间使用**英文逗号**分隔，不要使用空格或其他符号
- **首次运行**：建议手动触发一次以确保配置无误
- **费用**：Let's Encrypt 证书本身是免费的，但关联的阿里云 CDN、DNS 等服务可能会产生正常费用

## 在 Actions 里查看状态

github 修改了 action 的安全措施，fork 后需要去手动启用才能开始自动任务。需要在 Actions 里查看定时任务执行情况
![Image](https://cdn.fengxianhub.top/resources-master/638562892-f3255983-7032-4b18-b3f7-113b1346cdd3.png)

## 🔧 技术支持

如果您遇到问题，请：

1. 检查 GitHub Actions 日志中的错误信息
2. 确保所有秘密变量已正确设置
3. 确认阿里云 RAM 用户具有所需权限

---

至此，您就完成了所有设置，之后每隔约 60 天，GitHub 就会自动帮你免费续期并部署证书，一劳永逸。
