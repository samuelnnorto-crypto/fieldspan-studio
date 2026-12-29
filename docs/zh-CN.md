# Fieldspan 工程咨询官网

[单页英文介绍（PDF）](Fieldspan-Studio.pdf) · [English demo guide](en.md) · [返回仓库](../README.md)

独立开发演示，面向建筑师、工程咨询公司和施工团队。公司、地点、图像和客户资料均为演示创作。

## 启动

使用 Windows 便携包时，先完整解压，再双击对应的 Fieldspan 启动文件。源码版在仓库目录用 PowerShell 运行以下三行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py --open
```

保留启动窗口。默认首页为 http://127.0.0.1:5841/ ，管理后台在 /admin。每次启动生成新的 Access code，显示在启动窗口。停止服务按 Ctrl+C。

## 给客户演示

1. 切换右侧案例，点击 Explore our work，选择 Infrastructure 进入步桥案例。点击 Discuss a similar project 后服务类型会随案例自动带入。
2. 用虚构姓名和 `demo@example.com`，填一段超过 15 个字符的项目需求，提交后记下 FS 编号。只写入本机，无邮件发送。
3. 点击 Open studio desk，用启动窗口里的访问码登录。搜索编号后，改为 Reviewing 或 Quoted，补一条内部备注并保存。刷新核对。
4. 通过 Homepage 更换首页首图。Export all 导出所有询价，含四条标明 Demo 的样例。表格中的 Local form 表示自行填写的记录。

推荐英文讲解

> A visitor can open a relevant case study and submit a project brief. On the studio side I can find the same reference, record a follow-up and export the inquiry list. The sample business and inquiries are fictional.

数据文件保存在项目的 `instance/studio.sqlite3`。如果要从头演示，请先关掉程序并将该文件移到备份位置。分享源码时不要带上数据库、自己的导出表格或访问码。真实上线前需要另行配置域名、独立认证、邮件服务、访问控制和备份。
