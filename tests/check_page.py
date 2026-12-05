"""Automated checks for the Versalo landing page.
Usage: python3 tests/check_page.py <url>
Checks every requirement from the brief that a browser can verify.
"""
import json, sys
from playwright.sync_api import sync_playwright

url = sys.argv[1]
results = []

def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))

with sync_playwright() as p:
    b = p.chromium.launch()
    for width in (390, 360, 1280):
        ctx = b.new_context(viewport={"width": width, "height": 844}, is_mobile=width < 500, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto(url, wait_until="load")
        sw = pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        check(f"no sideways scroll at {width}px", sw[0] <= sw[1], f"scrollWidth={sw[0]} clientWidth={sw[1]}")
        ctx.close()

    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True)
    pg = ctx.new_page()
    pg.goto(url, wait_until="load")
    check("headline exact", pg.inner_text("h1").strip() == "Sell in 30 languages by Friday", pg.inner_text("h1"))
    check("three benefit blocks", pg.locator(".grid .card").count() == 3)
    check("pricing card Starter $19/month", "Starter" in pg.inner_text(".plan") and "$19" in pg.inner_text(".plan") and "/month" in pg.inner_text(".plan"))
    meta = pg.evaluate("""() => {
      const q = s => document.querySelector(s);
      return {
        title: document.title,
        desc: q('meta[name=description]')?.content,
        ogt: q('meta[property="og:title"]')?.content,
        ogd: q('meta[property="og:description"]')?.content,
        ogi: q('meta[property="og:image"]')?.content,
        canon: q('link[rel=canonical]')?.href
      };
    }""")
    for k, v in meta.items():
        check(f"meta {k} present", bool(v), v)
    check("og:image is absolute URL", (meta.get("ogi") or "").startswith("https://"), meta.get("ogi"))

    pg.evaluate("window.__noReload = 1")
    # empty submit
    pg.click("button[type=submit]")
    check("empty name shows error next to field", pg.inner_text("#name-error").strip() != "" and pg.get_attribute("#name", "aria-invalid") == "true", pg.inner_text("#name-error"))
    check("empty email shows error next to field", pg.inner_text("#email-error").strip() != "", pg.inner_text("#email-error"))
    check("no dataLayer push on invalid", pg.evaluate("(window.dataLayer||[]).length") == 0)
    # invalid emails
    for bad in ["kapil", "kapil@", "kapil@site", "a b@c.com", "x@y.c"]:
        pg.fill("#name", "Kapil")
        pg.fill("#email", bad)
        pg.click("button[type=submit]")
        check(f"invalid email rejected: {bad!r}", pg.inner_text("#email-error").strip() != "" and pg.is_visible("#lead-form"))
    check("name error clears once name is filled", pg.inner_text("#name-error").strip() == "")
    check("still no dataLayer push after invalid attempts", pg.evaluate("(window.dataLayer||[]).length") == 0)
    # valid
    pg.fill("#email", "kapil@example.com")
    pg.click("button[type=submit]")
    check("success message visible", pg.is_visible("#success"), pg.inner_text("#success"))
    check("form hidden after success", not pg.is_visible("#lead-form"))
    check("page did not reload", pg.evaluate("window.__noReload === 1"))
    dl = pg.evaluate("JSON.stringify(window.dataLayer)")
    check("dataLayer has exactly one generate_lead push", json.loads(dl) == [{"event": "generate_lead", "plan": "starter"}], dl)
    ctx.close()
    b.close()

failed = [r for r in results if not r[1]]
for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
print(f"\n{len(results)-len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
