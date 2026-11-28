"""Staging browser checks; serve repository locally before running."""
from playwright.sync_api import sync_playwright
import os
URL = os.environ.get("PREVIEW_URL", "http://127.0.0.1:8765/")
def check(page, width, height):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script("sessionStorage.setItem('preview-ajr-v24-arrived','1')")
    page.goto(URL, wait_until="domcontentloaded")
    page.wait_for_selector("html.fluid-edition")
    page.wait_for_function("!document.documentElement.classList.contains('arriving')")
    page.wait_for_timeout(250)
    p = page.locator("#fluid-profile")
    m = page.locator("#main-content")
    r = page.locator(".rail")
    assert p.is_visible() and m.is_visible()
    pb, mb = p.bounding_box(), m.bounding_box()
    if width <= 900:
        assert abs(pb["x"] + pb["width"]/2 - width/2) <= 16, pb
        assert page.locator("html").evaluate("(e)=>e.classList.contains('fluid-profile-front')")
        assert page.locator("#fluid-profile .formal-portrait").evaluate("(e)=>Math.abs(e.clientWidth-e.clientHeight)<=2")
        page.locator("#fluid-profile").evaluate("(el)=>window.scrollTo(0,el.offsetTop+el.offsetHeight+100)")
        page.wait_for_timeout(350)
    rb = r.bounding_box()
    assert r.is_visible() and rb
    assert pb["x"] >= -1 and pb["x"]+pb["width"] <= width+1, pb
    assert mb["x"] >= -1 and mb["x"]+mb["width"] <= rb["x"]+2, (mb, rb)
    assert rb["x"]+rb["width"] <= width, rb
    assert p.evaluate("(el)=>getComputedStyle(el).overflowY") == "visible"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    if width <= 900:
        assert pb["y"]+pb["height"] <= mb["y"]+1, (pb,mb)
        assert not page.locator("#profile-credential-fold").evaluate("(e)=>e.open")
        page.locator("#profile-credential-fold summary").click()
        assert page.locator("#profile-credential-fold").evaluate("(e)=>e.open")
        page.locator("#profile-credential-fold summary").click()
    page.locator('#project-index').scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    page.locator('.rail a[href="#project-index"]').click()
    page.wait_for_timeout(1200)
    assert page.locator("#project-index").is_visible()
    assert page.locator("#project-index .project .project-copy").first.evaluate("(e)=>getComputedStyle(e).backgroundColor") == "rgba(0, 0, 0, 0)"
    assert page.locator("#project-index .project .media").first.evaluate("(e)=>getComputedStyle(e).boxShadow") == "none"
    assert page.locator("#journey .scene-header span").first.evaluate("(e)=>getComputedStyle(e).opacity") == "1"
    assert page.locator("#journey .scene-header span").first.evaluate("(e)=>getComputedStyle(e).color") == page.locator("html").evaluate("(e)=>{const x=document.createElement('span');x.style.color=getComputedStyle(e).getPropertyValue('--accent');document.body.append(x);const c=getComputedStyle(x).color;x.remove();return c}")
    assert page.locator('.rail a[href="#project-index"]').get_attribute("aria-current") == "location"
    if width <= 599:
        assert page.locator("#project-index .project-index-grid").evaluate("(e)=>getComputedStyle(e).gridTemplateColumns.split(' ').length") == 1
    page.locator('#project-index a[href="#project-thesis"]').first.click()
    page.wait_for_timeout(850)
    assert page.locator("#project-thesis").is_visible()
    page.locator("#menu-trigger").click()
    assert page.locator("#site-menu").is_visible()
    page.locator("#theme-cycle").click()
    page.wait_for_timeout(1000)
    assert page.locator("html").get_attribute("data-ajr-theme") in ["light","dark"]
    page.locator("#menu-close").click()
    page.wait_for_timeout(650)
    assert not errors, errors
    print(f"PASS {width}x{height}", flush=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width,height in [(320,568),(390,844),(430,932),(768,1024),(1366,768),(1920,1080)]:
        context = browser.new_context(viewport={"width":width,"height":height}, reduced_motion="reduce", is_mobile=width<=430, has_touch=width<=430)
        try: check(context.new_page(),width,height)
        finally: context.close()
    browser.close()
