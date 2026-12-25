#!/usr/bin/env python3
"""Test an upload tool in headless Firefox against a built copy of the site.

    hugo --destination WORK/site
    uv run --with playwright python -I test_tool.py WORK/site GAME_DIR GOOD.sav BAD1,BAD2 WORK/out.html

Once per machine: uv run --with playwright playwright install firefox
BAD files should be rejected: junk bytes, and a save from another game.
"""
import functools, http.server, sys, threading

from playwright.sync_api import sync_playwright

site, folder, good, bad, out = sys.argv[1:]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.firefox.launch()
    page = browser.new_page(viewport={"width": 900, "height": 800})
    errors, posts = [], []
    # print the Python traceback, not just "Error"
    page.add_init_script("const e=console.error; console.error=(...a)=>e(a.map(x=>String(x&&x.message||x)).join(' '))")
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    page.on("request", lambda r: r.method != "GET" and posts.append(r.url))
    page.goto(f"http://127.0.0.1:{server.server_port}/{folder}/tool/")
    page.wait_for_function("!document.querySelector('#save').disabled", timeout=120000)
    page.set_input_files("#save", good)
    page.wait_for_timeout(500)
    page.wait_for_function("!document.querySelector('#status').textContent.startsWith('Reading')", timeout=120000)
    print(page.inner_text("#status"), page.locator("#links a").all_inner_texts())
    if page.locator("#links a").count():
        with page.expect_download() as download:
            page.click("text=Download the report (HTML)")
        download.value.save_as(out)
    for name in bad.split(","):
        page.set_input_files("#save", name)
        page.wait_for_timeout(1500)
        print("rejected?", page.locator("#links a").count() == 0, "|", page.inner_text("#status"))
    print("errors:", errors, "non-GET requests:", posts)
    browser.close()
server.shutdown()
