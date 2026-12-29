# Fieldspan Studio · Engineering website / 工程设计公司官网

Fieldspan Studio pairs a responsive engineering website with a private inquiry desk. Browse a project as a visitor and submit a brief. Then sign in as the studio, find the same inquiry by its reference, update its status and export it to Excel. The practice, projects and inquiries are fictional. The architectural images are AI-generated concepts.

Fieldspan Studio 为工程设计公司提供响应式官网和内部询盘管理后台。你可以先以访客身份浏览案例、提交项目需求，再登录后台，用回执编号找到同一条询盘，更新跟进状态并导出 Excel。示例中的公司、项目和询盘均为虚构，建筑效果图由 AI 生成。

[One-page overview (PDF)](docs/Fieldspan-Studio.pdf) · [English demo guide](docs/en.md) · [Inquiry form](docs/field-form.jpg) · [Mobile view](docs/field-mobile.jpg) · [Concept imagery](docs/IMAGERY.md)<br>
[单页英文介绍（PDF）](docs/Fieldspan-Studio.pdf) · [中文演示说明](docs/zh-CN.md) · [询盘表单](docs/field-form.jpg) · [手机版界面](docs/field-mobile.jpg) · [概念图说明](docs/IMAGERY.md)

![Fieldspan homepage showing a coastal house and project navigation / Fieldspan 首页的海滨住宅与项目导航](docs/field-hero.jpg)

<a name="run-locally"></a>

## Run locally · 本地运行

Tested on Windows with 64-bit Python 3.12. Open PowerShell in the repository root and run the following commands.

已在 Windows 和 64 位 Python 3.12 环境下测试。请在仓库根目录打开 PowerShell，依次运行以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py --open
```

On macOS or Linux, create the environment with `python3.12 -m venv .venv` and use `.venv/bin/python` in the last two commands. The default address is [127.0.0.1:5841](http://127.0.0.1:5841/). Add `--port 0` to the launch command to choose an available port. No third-party API keys or frontend build are needed.

在 macOS 或 Linux 上，用 `python3.12 -m venv .venv` 创建虚拟环境，后两条命令中的 Python 路径改用 `.venv/bin/python`。默认访问地址为 [127.0.0.1:5841](http://127.0.0.1:5841/)。在启动命令末尾加上 `--port 0` 可自动选择可用端口。无需第三方 API 密钥，也无需构建前端。

<a name="a-two-minute-walkthrough"></a>

## A two-minute walkthrough · 两分钟演示

1. Under **Selected work**, choose **Infrastructure**. Open the bridge project and select **Discuss a similar project**. The form preselects the relevant service.<br>
   在 **Selected work**（精选案例）中选择 **Infrastructure**（基础设施）。打开桥梁项目，点击 **Discuss a similar project**（咨询同类项目）。表单会自动选中对应的服务类型。
2. Enter fictional contact details such as `trail@example.com` and a short project brief. Submit once and note the reference on the receipt.<br>
   填写虚构的联系方式，例如 `trail@example.com`，再简要描述项目需求。提交一次，记下回执上的询盘编号。
3. Open **Studio desk** in the footer. Enter the access code printed in the server window. Search for the reference, set the stage to **Reviewing**, add a note and save. Refresh to verify the changes.<br>
   点击页脚的 **Studio desk**（管理后台），输入启动窗口显示的访问码。按编号找到询盘，将状态改为 **Reviewing**（审核中），添加备注并保存。刷新页面，确认修改已保留。
4. Choose **Export all** to download a filterable Excel file. The four sample inquiries are marked as demo data. Use **Homepage** to change which project visitors see first.<br>
   点击 **Export all**（全部导出）下载可筛选的 Excel 文件，其中四条示例询盘均标为 **Demo**（演示数据）。通过 **Homepage**（首页设置）可更换访客首先看到的项目。

![Private inquiry desk with a saved follow-up note / 管理后台中已保存的询盘跟进备注](docs/field-desk.jpg)

<a name="implementation"></a>

## Implementation · 技术实现

- The **website** uses semantic HTML, Jinja, local variable fonts, native dialogs and JavaScript ES modules. It supports touch navigation and respects reduced-motion settings.<br>
  **网站前端**采用语义化 HTML、Jinja 模板、本地可变字体、浏览器原生对话框和 JavaScript ES 模块，支持触屏导航，并遵循系统的减少动态效果设置。
- Flask and Waitress serve the app on the loopback interface. **SQLite transactions** use a unique request ID to prevent duplicate submissions and a revision number to reject edits based on an outdated record.<br>
  Flask 和 Waitress 只在本机回环地址提供服务。**SQLite 事务**通过唯一请求编号防止重复提交，并通过版本号阻止旧记录覆盖其他人刚保存的修改。
- The public submission endpoint returns only the inquiry reference. The **private desk** requires a signed session with a two-hour lifetime. Each launch generates a random access code unless you set `FIELDSPAN_KEY` in the environment. Keep the code private. Restarting invalidates previous sessions.<br>
  公开表单提交后只返回询盘编号。**管理后台**使用有效期为两小时的签名会话。除非设置环境变量 `FIELDSPAN_KEY`，否则每次启动都会生成随机访问码。请妥善保管访问码。重启后，原有会话失效。
- SQLite stores **inquiry data** in `instance/studio.sqlite3` between runs. To start a fresh demo, stop the app and move the database to a backup location. Excel files are generated in memory with automatic formula and hyperlink detection disabled.<br>
  **询盘数据**保存在 `instance/studio.sqlite3` 中，重启后仍可查看。如需从初始数据重新演示，请先停止应用，再把数据库移到备份目录。Excel 文件在内存中生成，导出时不会自动将文本转换为公式或超链接。

This local demo does not send email, run a public service or calculate engineering fees. A production deployment would need managed user accounts, HTTPS, abuse prevention, backups, privacy and retention policies, and a notification service.

本演示仅在本机运行，不发送邮件、不对公网提供服务，也不计算工程设计费用。正式上线前还需配置用户身份管理、HTTPS、防滥用措施、数据备份、隐私与数据保留规则以及通知服务。

<a name="verification"></a>

## Verification · 测试与验证

Install the development dependencies and run the tests from the repository root.

在仓库根目录安装开发依赖并运行测试。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Tests cover page rendering, input validation, login rate limits, request origin checks, duplicate submissions, stale edits, persistence and Excel cell types. They use temporary databases only. See [browser assets and licenses](licenses/README.md).

测试涵盖页面渲染、输入校验、登录频率限制、请求来源检查、重复提交、编辑冲突、数据持久化和 Excel 单元格类型。测试只使用临时数据库。另见[前端资源与许可说明](licenses/README.md)。
