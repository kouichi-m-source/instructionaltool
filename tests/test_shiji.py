"""`.shiji` の読み込みを、実際のブラウザで確かめる。"""
import json
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

HTML = Path(__file__).resolve().parent.parent / "instructionaltool.html"
PNG = ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwAD"
       "hgGAWjR9awAAAABJRU5ErkJggg==")
EVIL = 'a"><image href="x:" onerror="window.__pwned=1"/><g x="'


def page(pid="p1", **kw):
    return {"id": pid, "name": "図面", "src": PNG, "w": 800, "h": 600, **kw}


def point(sid="s1", pid="p1", **kw):
    return {"id": sid, "type": "point", "page": pid, "x": 10, "y": 20, "text": "ここ", **kw}


def doc(pages, shapes):
    return {"app": "instructionaltool", "v": 2, "opacity": 0.6, "pages": pages, "shapes": shapes}


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def tool(browser):
    g = browser.new_page()
    g.alerts = []
    g.errors = []
    g.on("dialog", lambda d: (g.alerts.append(d.message), d.accept()))
    g.on("pageerror", lambda e: g.errors.append(str(e)))
    g.goto(HTML.as_uri())
    yield g
    g.close()


def load(g, data):
    g.set_input_files("#openInput", files=[{
        "name": "t.shiji", "mimeType": "application/json",
        "buffer": json.dumps(data).encode("utf-8")}])
    g.wait_for_timeout(500)
    return g.evaluate("() => window.__app.state")


def test_normal_file_keeps_ids_and_text(tool):
    state = load(tool, doc([page()], [point()]))
    assert state["pages"][0]["id"] == "p1"
    assert state["shapes"][0]["id"] == "s1"
    assert state["shapes"][0]["text"] == "ここ"
    assert tool.alerts == [] and tool.errors == []


@pytest.mark.parametrize("data", [
    doc([page()], [point(sid=EVIL)]),
    doc([page(EVIL)], [point(pid=EVIL)]),
], ids=["shape-id", "page-id"])
def test_script_in_id_does_not_run(tool, data):
    state = load(tool, data)
    assert tool.evaluate("() => window.__pwned") is None
    assert EVIL not in (state["shapes"][0]["id"], state["pages"][0]["id"])
    # 置き換えた後も、図形は元の画像に結び付いている
    assert state["shapes"][0]["page"] == state["pages"][0]["id"]
    assert tool.locator("#svg g[data-id]").count() > 0


def test_duplicate_shape_ids_are_separated(tool):
    state = load(tool, doc([page()], [point(), point()]))
    assert len({s["id"] for s in state["shapes"]}) == 2


@pytest.mark.parametrize("data", [
    doc([page()], [point(type="constructor", pts=[[1, 1], [9, 9]])]),
    doc([page(w="Infinity")], []),
    doc([page(), page()], []),
    doc([page()], [point(pid="nothing")]),
], ids=["fake-type", "infinite-size", "duplicate-page", "unknown-page"])
def test_broken_file_is_rejected(tool, data):
    state = load(tool, data)
    assert state["pages"] == []
    assert tool.alerts and "開けませんでした" in tool.alerts[0]
