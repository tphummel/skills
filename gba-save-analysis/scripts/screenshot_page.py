#!/usr/bin/env python3
"""Screenshot a built report, to look it over by eye.

Usage: uv run --with playwright python -I screenshot_page.py /abs/index.html out.png ["Heading to start at"]
Without a heading the whole page is captured.
"""
import sys

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.firefox.launch()
    page = browser.new_page(viewport={"width": 1100, "height": 1600})
    page.goto("file://" + sys.argv[1])
    if len(sys.argv) > 3:
        page.evaluate("t => [...document.querySelectorAll('h2,h3')].find(h => h.textContent === t).scrollIntoView()", sys.argv[3])
    page.screenshot(path=sys.argv[2], full_page=len(sys.argv) == 3)
    print("height", page.evaluate("document.documentElement.scrollHeight"),
          "images ok", page.evaluate("[...document.images].every(i => i.naturalWidth > 0)"))
    browser.close()
