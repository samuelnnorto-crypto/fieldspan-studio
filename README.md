# Fieldspan Studio

A responsive engineering practice website with a private inquiry desk. Try the visitor journey, sign in as the studio and follow the same brief through to a spreadsheet. The practice, imagery, projects and sample inquiries are fictional.

Fieldspan Studio 为工程设计公司提供响应式官网和内部询盘管理后台。你可以先以访客身份浏览案例、提交项目需求，再登录后台，用回执编号找到同一条询盘，更新跟进状态并导出 Excel。示例中的公司、项目和询盘均为虚构，建筑效果图由 AI 生成。

[One-page overview (PDF)](docs/Fieldspan-Studio.pdf) · [English demo guide](docs/en.md) · [中文演示说明](docs/zh-CN.md) · [Inquiry form](docs/field-form.jpg) · [Mobile view](docs/field-mobile.jpg) · [Concept imagery](docs/IMAGERY.md)

![Fieldspan desktop homepage with a coastal house and the work browser](docs/field-hero.jpg)

## Run locally

Tested on Windows with 64-bit Python 3.12. From the repository directory, run the following in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py --open
```

On macOS or Linux, use `python3.12 -m venv .venv`, then use `.venv/bin/python` for the last two commands. The default address is [127.0.0.1:5841](http://127.0.0.1:5841/). Pass `--port 0` to choose a free local port. No third-party API keys or frontend build are needed.

## A two-minute walkthrough

1. Choose **Infrastructure** under Selected work. Open the bridge case and select **Discuss a similar project**. The service is already selected.
2. Enter fictional details, for example `trail@example.com` and a short site brief. Submit once and note the reference.
3. Open **Studio desk** at the bottom of the site. The current access code is printed in the server window. Search for the reference, switch the stage to **Reviewing**, add a note and save. Refresh to check persistence.
4. **Export all** creates a filterable Excel file that labels the four demo entries separately. **Homepage** changes the first project seen by the next visitor.

![Private inquiry desk with a saved follow-up note](docs/field-desk.jpg)

## Implementation

- Semantic HTML, Jinja, local variable fonts, native dialogs, touch navigation, reduced motion and ES modules.
- Flask and Waitress on loopback. SQLite transactions use a unique client request ID to absorb repeat submissions and a revision number to reject stale edits.
- The public endpoint returns only the reference. Desk routes require a signed session and expire after two hours. The startup code is randomized unless you supply `FIELDSPAN_KEY` in the environment. Keep the code private. A restart invalidates previous sessions.
- SQLite data lives in `instance/studio.sqlite3` and stays there between runs. Stop the app and archive that local file before starting a clean demo. Exports are built in memory, with automatic link and formula conversion disabled.

This is a local portfolio build. It does not send email, host a public service or calculate engineering fees. A production deployment would need managed identity, HTTPS, abuse controls, backups, privacy and retention rules, and a delivery channel for notifications.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

The tests cover pages, validation, login throttling, origin checks, duplicate submission, stale edits, persistence and Excel cell types. Tests create temporary databases only. Browser assets and the original licenses are listed under [licenses](licenses/README.md).
