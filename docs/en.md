# Fieldspan Studio · Demo guide

[Back to the repository](../README.md) · [One-page overview (PDF)](Fieldspan-Studio.pdf) · [中文说明](zh-CN.md)

A design practice needs a simple way to turn a portfolio visit into a usable project brief. Fieldspan connects the two sides of that exchange. A visitor can start from a similar project, while the studio can follow up without copying form submissions into a separate tracker.

This is an independent software demonstration. The engineering practice, projects, imagery and inquiries are fictional.

## Start the demo

If you have the Windows portable edition, extract the entire archive and use the Fieldspan launcher. For the source edition, open PowerShell in the project folder with Python 3.12 installed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py --open
```

The home page opens at [127.0.0.1:5841](http://127.0.0.1:5841/) by default. Keep the terminal open and note its **Access code** for the studio desk. If the port is busy, append `--port 0` and follow the URL printed in the terminal.

## Follow one brief from inquiry to export

### 1. Explore the work

Use the arrows on the home page, or swipe on a phone. Select **Explore our work → Infrastructure**. Open **Alder Gorge Crossing** and choose **Discuss a similar project**. The form should already show **Bridges & access**.

### 2. Submit a fictional inquiry

Use a sample such as **June Reed**, **june@example.com**, **Harbor Trail Studio** and a project budget of **$500k – $2m**. A suitable brief would be the following.

> Our trail needs an accessible 24 m crossing. Could you propose a feasibility study for the west bank and compare two bridge options?

Choose **Submit inquiry**. The receipt shows an **FS-** reference. It is generated for this submission, so yours will differ from the screenshots.

![A fictional bridge inquiry in the visitor form](field-form.jpg)

### 3. Review it from the studio side

Open **Studio desk** from the receipt or the footer. Enter the access code in your server window. Search for the reference or company name, set the stage to **Reviewing**, add a private note and choose **Save changes**. Refresh the page. Both the stage and the note should still be there.

**Show demo data** controls the four seed inquiries shown in the list. **Export all** downloads every row, including demo data, and distinguishes it from local form submissions in the Source column.

![The matching brief with its private follow-up note](field-desk.jpg)

### 4. Change what visitors see

Choose **Homepage**, select **Cedar Reading Hall** and save. Open **View site** to verify the new first image. Restore **Headland House** the same way.

## Suggested presentation

> Start with the bridge project. Its inquiry form already knows which service the visitor is interested in. When I submit this brief, the studio sees the same reference, can assign a stage and keeps its working notes private. I can also change the first project on the home page without editing code.

## Data and limits

The app runs on the local computer. Submissions are saved to `instance/studio.sqlite3`. No email is sent. Keep access codes, exports and databases private. To start with fresh demo data, stop the app with Ctrl+C, move the database to a backup location and restart. Real deployments would need managed user access, hosting, secure transport and a retention policy.

