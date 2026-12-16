"""Count what a player must do and read for the incumbent's in-match 'what to buy' answer (read-only).

Usage: python glance_probe.py <incumbent_checkout>. Sets a 3-hero enemy team as the incumbent's own test does,
then reports pre-match interactions and the words in the answer card.
"""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
html = (Path(sys.argv[1]) / "dist/Deadlock_Companion.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx = b.new_context(viewport={"width": 1280, "height": 860}, reduced_motion="reduce")
    ctx.add_init_script("window.CompanionSplash={settingsRow(){},stub:true}")
    ctx.route("http**://**/*", lambda r: r.abort())
    page = ctx.new_page(); page.goto(html + "#hero/haze/builds"); page.locator(".mb-root").wait_for()
    clicks = 0
    page.locator(".mb-team .mb-slot:not(.is-on)").click(); clicks += 1
    page.locator("#ux-team").wait_for(state="visible")
    for name in ["Seven", "Paige", "Dynamo", "Abrams", "Haze", "Ivy"]:
        page.locator("#ux-team .ux-team-pick", has_text=name).first.click(); clicks += 1
    page.locator("#ux-team .ux-dialog-footer button", has_text="Done").click(); clicks += 1
    page.wait_for_function("document.querySelectorAll('.mb-team .mb-slot.is-on').length === 6")
    card = page.locator(".mb-answer")
    text = card.inner_text()
    box = card.bounding_box()
    above_fold = box["y"] + box["height"] <= 860
    out = {"enemy_team_setup_clicks": clicks, "answer_words": len(text.split()), "answer_text": " ".join(text.split())[:400], "answer_top_px": round(box["y"]), "answer_fully_visible_at_load": above_fold}
    b.close()
print(json.dumps(out, indent=1))
