"""Exercise online display and export with delayed, local-only snapshots."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.route('https://court.invalid/**', lambda route: route.fulfill(
        path=Path(__file__).resolve().parents[1] / 'Web/Basalt-Court.html'))
    page.goto('https://court.invalid/?classic=1&key=TEST_ONLY')
    page.evaluate("""() => {
      window.WebSocket = class {
        readyState = 1
        send(data) { this.seq = JSON.parse(data).seq }
        close() { this.readyState = 3 }
        snapshot(ack) {
          this.onmessage({data:JSON.stringify({id:0,ack,w:this.server})})
        }
      }
      start(0)
      sock.server = match(3)
      sock.snapshot(0)
      keys.KeyW = 1
    }""")
    page.wait_for_function('sock.seq && view.players[0].x > w.players[0].x', timeout=3000)
    page.wait_for_timeout(90)
    page.evaluate("""() => {
      const ack = sock.seq
      sock.server.tick = 12
      sock.server.time = .2
      sock.snapshot(ack)
    }""")
    page.wait_for_function('link.pose === null')
    page.keyboard.press('q')
    page.locator('#practice').click()
    page.locator('#review').click()
    with page.expect_download() as download:
        page.locator('#saveTrace').click()
    data = json.loads(download.value.path().read_text())
    assert data['network']['inputAckMs']['samples'] == 1
    assert all(f['players'][0]['x'] == -14.4 for f in data['frames'])
    assert 'TEST_ONLY' not in str(data) and not errors, errors
    print('PASS immediate walk, delayed ack, stall, authoritative trace and local export')
    browser.close()
