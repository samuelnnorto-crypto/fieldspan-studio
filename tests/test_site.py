import uuid
from io import BytesIO

import pytest
from app import create_app
from openpyxl import load_workbook
from studio import BUDGETS, SERVICES

HEADERS = {"X-Local-App": "fieldspan"}


@pytest.fixture()
def site(tmp_path):
    return create_app(
        dict(DATABASE=tmp_path / "site.sqlite", OWNER_KEY="local-test-code", TESTING=True)
    )


@pytest.fixture()
def browser(site):
    return site.test_client()


def login(c):
    r = c.post("/api/login", json={"key": "local-test-code"}, headers=HEADERS)
    assert r.status_code == 200


def sample(**kwargs):
    draft = dict(
        name="Leila Reed",
        email="leila@example.org",
        service=SERVICES[0][0],
        budget=BUDGETS[2],
        details="Can you price a timber frame for this site?",
        request_id=str(uuid.uuid4()),
    )
    return draft | kwargs


def test_pages_and_headers(browser):
    for path in ["/", "/work/headland", "/work/gorge", "/work/reading-room", "/admin"]:
        response = browser.get(path)
        assert response.status_code == 200
        assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert browser.get("/work/missing").status_code == 404
    assert browser.get("/", headers={"Host": "not-local.example"}).status_code == 400


def test_cross_site_and_login(browser):
    assert browser.post("/api/inquiries", json=sample()).status_code == 403
    assert (
        browser.post(
            "/api/inquiries",
            json=sample(),
            headers=HEADERS | {"Origin": "https://unrelated.example"},
        ).status_code
        == 403
    )
    assert browser.post("/api/login", json={"key": "bad"}, headers=HEADERS).status_code == 401
    assert (
        browser.get("/api/desk").status_code
        == browser.get("/api/inquiries.xlsx").status_code
        == 401
    )
    assert browser.put("/api/featured", headers=HEADERS, json={"id": "gorge"}).status_code == 401
    assert browser.patch("/api/leads/FS-DEMO-01", headers=HEADERS, json={}).status_code == 401
    login(browser)
    assert len(browser.get("/api/desk").json["leads"]) == 4
    browser.post("/api/logout", headers=HEADERS)
    assert browser.get("/api/desk").status_code == 401


@pytest.mark.parametrize(
    "invalid",
    [
        {"name": "  "},
        {"service": "Other"},
        {"details": "too short"},
        {"email": "oops@example"},
        {"budget": 5},
        {"request_id": "-"},
        {"company": "a" * 121},
        {"details": "A" * 2501},
    ],
)
def test_invalid_inquiries(browser, invalid):
    r = browser.post("/api/inquiries", json=sample(**invalid), headers=HEADERS)
    assert r.status_code == 422


def test_full_workflow(browser, site):
    data = sample(company="=1+2", location="Oregon")

    def submit():
        return browser.post("/api/inquiries", json=data, headers=HEADERS)

    ref = submit().json["reference"]
    assert ref == submit().json["reference"]
    login(browser)
    rows = browser.get("/api/desk").json["leads"]
    assert len(rows) == 5 and rows[0]["ref"] == ref and not rows[0]["sample"]
    url = f"/api/leads/{ref}"
    update = dict(stage="Quoted", notes="Awaiting plan.", version=1)
    assert browser.patch(url, json=update, headers=HEADERS).status_code == 200
    assert browser.patch(url, json=update, headers=HEADERS).status_code == 409
    assert (
        browser.patch(url, json={**update, "stage": "Unlisted"}, headers=HEADERS).status_code == 422
    )
    output = browser.get("/api/inquiries.xlsx")
    sheet = load_workbook(BytesIO(output.data)).active
    assert sheet["G2"].value == "=1+2" and sheet["G2"].data_type == "s"
    assert sheet["L2"].value == "Awaiting plan." and sheet["D2"].value == "Quoted"
    assert browser.put("/api/featured", json={"id": "gorge"}, headers=HEADERS).status_code == 200
    restarted = create_app(
        {"DATABASE": site.config["DATABASE"], "OWNER_KEY": "local-test-code"}
    ).test_client()
    login(restarted)
    assert restarted.get("/api/desk").json["leads"][0]["notes"] == "Awaiting plan."
    html = restarted.get("/").text
    assert html.index("gorge.webp") < html.index("headland.webp")
    assert "Awaiting plan." not in html and "leila@example.org" not in html


def test_login_throttled(browser):
    for _ in range(8):
        assert browser.post("/api/login", headers=HEADERS, json={"key": ""}).status_code == 401
    assert browser.post("/api/login", headers=HEADERS, json={"key": ""}).status_code == 429
