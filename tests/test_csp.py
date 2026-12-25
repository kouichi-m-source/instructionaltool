"""通信制限(CSP)を入れても機能が動き、外部へは送れないことを確かめる。"""
import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def make_pdf():
    """文字を1行だけ書いた、1ページのPDF。"""
    text = b"BT /F1 24 Tf 20 100 Td (Hello) Tj ET"
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(text), text),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (i, body)
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
    return out


@pytest.fixture(scope="module")
def url():
    # exe版と同じように、ローカルのHTTPサーバー経由で開く
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d/instructionaltool.html" % server.server_port
    server.shutdown()


@pytest.fixture
def tool(url):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        g = browser.new_page(accept_downloads=True)
        g.problems = []
        g.on("pageerror", lambda e: g.problems.append(str(e)))
        g.on("console", lambda m: m.type in ("error", "warning") and g.problems.append(m.text))
        g.goto(url)
        yield g
        browser.close()


def test_pdf_export_and_help_work(tool):
    tool.set_input_files("#fileInput", files=[
        {"name": "t.pdf", "mimeType": "application/pdf", "buffer": make_pdf()}])
    tool.wait_for_function("() => window.__app.state.pages.length === 1")
    tool.keyboard.press("r")
    tool.mouse.click(400, 400)
    for button in ("#btnZip", "#btnSave"):
        with tool.expect_download():
            tool.click(button)
    with tool.expect_popup() as info:
        tool.click("#btnHelp")
    help_page = info.value
    help_page.click("#next")
    assert help_page.locator(".step").nth(1).is_visible()
    assert tool.problems == []


def test_external_requests_are_blocked(tool):
    hits = []

    class Outside(Quiet):
        def do_GET(self):
            hits.append(self.path)
            self.send_response(204)
            self.end_headers()

        do_POST = do_GET

    outside = ThreadingHTTPServer(("127.0.0.1", 0), Outside)
    threading.Thread(target=outside.serve_forever, daemon=True).start()
    try:
        blocked = tool.evaluate("""base => new Promise(done => {
            const seen = new Set();
            document.addEventListener('securitypolicyviolation', e => seen.add(e.effectiveDirective));
            const s = document.createElement('script');
            s.textContent = `fetch('${base}/fetch').catch(() => {});
                new Image().src = '${base}/image';
                navigator.sendBeacon('${base}/beacon', 'x');`;
            document.body.appendChild(s);
            setTimeout(() => done([...seen].sort()), 700);
        })""", "http://127.0.0.1:%d" % outside.server_port)
    finally:
        outside.shutdown()
    assert blocked == ["connect-src", "img-src"]
    assert hits == []
