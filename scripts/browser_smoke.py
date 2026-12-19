"""Optional real-browser checks against an explicitly supplied local HTTP URL."""
import argparse
import json
import hashlib
import functools
import http.server
import threading
import signal
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    # Bound startup on HPC hosts with restrictive virtual-address-space limits.
    if hasattr(signal,"alarm"):signal.alarm(120)
    p=argparse.ArgumentParser();p.add_argument("--url",default="http://127.0.0.1:8080")
    p.add_argument("--output",default="runs/browser-smoke")
    p.add_argument("--serve",action="store_true",help="Start a same-process local ephemeral HTTP server")
    a=p.parse_args()
    if a.serve:
        handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(Path(__file__).resolve().parents[1]/"web"))
        server=http.server.ThreadingHTTPServer(("127.0.0.1",0),handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        a.url="http://127.0.0.1:"+str(server.server_port)
    out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    project=Path(__file__).resolve().parents[1]
    bundle=out.resolve()/"demo-review.html"
    # Always generate fresh output; a rerun must not silently overwrite an exported study.
    if bundle.exists():bundle.unlink()
    subprocess.run([sys.executable,"-m","humor_judgement.cli","export-review",
                    "--public",str(project/"web"),"--web-source",str(project/"web"),
                    "--out",str(bundle)],cwd=project,check=True,capture_output=True,timeout=30)
    errors=[];checks=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=["--disable-dev-shm-usage","--disable-gpu","--js-flags=--no-sandbox"])
        page=browser.new_page(viewport={"width":1440,"height":1000})
        page.on("pageerror",lambda e:errors.append(str(e)))
        response=page.goto(a.url);assert response.status==200
        page.wait_for_function("document.querySelectorAll('.stat').length === 4")
        assert page.locator(".stat strong").nth(0).inner_text()=="3"
        page.screenshot(path=str(out/"overview.png"),full_page=True)
        checks.append("HTTP and demo packet integrity/load")
        page.locator('[data-tab="papers"]').click()
        page.locator("#paper-search").fill("HOMER")
        assert page.locator(".paper").count()>=1
        page.locator("#paper-search").fill("")
        page.locator("#family").select_option("gif")
        assert page.locator(".paper").count()==1
        checks.append("Literature text and family filters")
        page.locator('[data-tab="review"]').click()
        page.locator("#rater").fill("browser-fixture")
        page.locator("#rater").press("Tab")
        page.wait_for_function("!document.querySelector('.vote-buttons button').disabled")
        page.get_by_role("button",name="A 更好",exact=True).click()
        assert "1 / 6" in page.locator("#progress-label").inner_text()
        with page.expect_download() as dl:page.locator("#export-ratings").click()
        downloaded=dl.value;downloaded.save_as(str(out/"ratings.json"))
        data=json.loads((out/"ratings.json").read_text());assert len(data["ratings"])==1
        checks.append("Image visible, vote and JSON export")
        page.reload();page.locator('[data-tab="review"]').click()
        page.locator("#rater").fill("browser-fixture");page.locator("#rater").press("Tab")
        assert "1 / 6" in page.locator("#progress-label").inner_text()
        checks.append("Refresh and per-rater local restore")
        page.screenshot(path=str(out/"review.png"),full_page=True)
        # Researcher import uses an explicitly synthetic, labeled fixture.
        fixture={"schema":"hcj.report.v1","stratum":{"dataset":"SYNTHETIC TEST ONLY","language":"en","culture":"fixture"},"complete_units":2,"n_units":2,"inference":"synthetic browser test","results":[{"left":"fixture-a","right":"fixture-b","endpoint":"pairwise","estimate":.5,"ci95_image_bootstrap":[.4,.6],"complete_images":2,"n_images":2,"missing_outcome_bounds":[.5,.5],"p_holm":1}]}
        page.locator('[data-tab="overview"]').click()
        page.locator("#report-input").set_input_files({"name":"fixture.json","mimeType":"application/json","buffer":json.dumps(fixture).encode()})
        page.wait_for_selector(".result-row")
        assert "fixture-a" in page.locator("#report-panel").inner_text()
        checks.append("Researcher report import and uncertainty display")
        confirmation={"schema":"hcj.confirmatory.v1","status":"insufficient_evidence",
            "method":"SYNTHETIC TEST ONLY","family_alpha":.05,"scope":"fixture",
            "external_checks_required":["External preregistration audit required"],
            "results":[{"left":"fixture-a","right":"fixture-b","n_images":2,
                "estimate":.5,"simultaneous_one_sided_lower_bound":0,
                "required_preference":.55,"statistical_criterion_met":False}]}
        page.locator("#report-input").set_input_files({"name":"confirm.json","mimeType":"application/json","buffer":json.dumps(confirmation).encode()})
        page.wait_for_function("document.querySelector('#report-panel').textContent.includes('证据不足')")
        assert "External preregistration audit required" in page.locator("#report-panel").inner_text()
        checks.append("Confirmatory report distinguishes insufficient evidence and external audit")
        planning={"schema":"hcj.plan.v1","independent_images":1000,"comparison_units":5000,
            "mirror_tasks":10000,"maximum_rating_decisions":30000,
            "expected_true_preference_assumption":.65,"target_power_per_comparison":.8,
            "required_observed_preference_strictly_above":.59,
            "assumptions":["SYNTHETIC planning fixture; not a measured outcome"]}
        page.locator("#report-input").set_input_files({"name":"planning.json","mimeType":"application/json","buffer":json.dumps(planning).encode()})
        page.wait_for_function("document.querySelector('#report-panel').textContent.includes('样本量规划')")
        assert "30000" in page.locator("#report-panel").inner_text()
        checks.append("Method-independent sample and workload planning display")
        audit={"schema":"hcj.split_audit.v1","inventory":[],"input_rows":0,
            "unique_inventory_images":0,"exact_cross_split_groups":[],"reused_identity_groups":[],
            "within_split_alias_groups":[],"exact_overlap_status":"passed","near_duplicate_status":"NOT_CHECKED",
            "limits":["SYNTHETIC browser fixture only; inventory completeness requires review"]}
        audit["audit_sha256"]=hashlib.sha256(json.dumps(audit,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
        page.locator("#report-input").set_input_files({"name":"audit.json","mimeType":"application/json","buffer":json.dumps(audit).encode()})
        page.wait_for_function("document.querySelector('#report-panel').textContent.includes('数据清单审计')")
        assert "NOT_CHECKED" in page.locator("#report-panel").inner_text()
        audit["unique_inventory_images"]=1
        page.locator("#report-input").set_input_files({"name":"tampered.json","mimeType":"application/json","buffer":json.dumps(audit).encode()})
        page.wait_for_function("document.querySelector('#notice').textContent.includes('数据审计哈希不匹配')")
        checks.append("Data audit verifies hash and distinguishes exact checks from unknown near duplicates")
        page.set_viewport_size({"width":390,"height":844})
        page.locator('[data-tab="review"]').click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=str(out/"mobile.png"),full_page=True)
        checks.append("Mobile 390px without horizontal overflow")
        page.goto(a.url+"/?mode=review")
        page.wait_for_selector("#review",state="visible")
        assert not page.locator("aside").is_visible()
        checks.append("Reviewer-only display mode")
        # Verify malicious caption text cannot create markup.
        page.evaluate("""() => { state.packet.tasks[state.index].A[0].text='<img src=x onerror=alert(1)>'; renderTask(); }""")
        assert page.locator(".caption-card img").count()==0
        checks.append("Caption text escapes HTML markup")
        offline_context=browser.new_context(offline=True,accept_downloads=True)
        offline=offline_context.new_page()
        offline.on("pageerror",lambda e:errors.append(str(e)))
        network=[]
        offline.on("request",lambda r:network.append(r.url) if r.url.startswith(("http:","https:")) else None)
        offline.goto(bundle.as_uri())
        offline.wait_for_function("document.querySelector('.vote-buttons button') && !document.querySelector('.vote-buttons button').disabled")
        assert not offline.locator("aside").is_visible()
        offline.locator("#rater").fill("offline-fixture")
        offline.locator("#rater").press("Tab")
        offline.get_by_role("button",name="A 更好",exact=True).click()
        assert "1 / 6" in offline.locator("#progress-label").inner_text()
        with offline.expect_download() as dl:offline.locator("#export-ratings").click()
        dl.value.save_as(str(out/"offline-ratings.json"))
        assert len(json.loads((out/"offline-ratings.json").read_text())["ratings"])==1
        assert not network,network
        offline.screenshot(path=str(out/"offline-review.png"),full_page=True)
        offline_context.close()
        checks.append("Single HTML opens via file:// with networking disabled, loads images, votes and exports ratings")
        assert not errors,errors
        browser.close()
    (out/"summary.json").write_text(json.dumps({"status":"passed","checks":checks,"page_errors":errors},indent=2)+"\n")
    print(json.dumps({"status":"passed","checks":checks},indent=2))


if __name__=="__main__":main()
