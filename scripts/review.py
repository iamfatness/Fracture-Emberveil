"""Create a self-contained internal comparison from local capture, Blender and pacing runs."""
from pathlib import Path
import argparse, base64, json, subprocess, html

root = Path(__file__).resolve().parents[1]
out = root / 'output'
parser = argparse.ArgumentParser()
parser.add_argument('benchmark', type=Path)
parser.add_argument('destination', type=Path)
parser.add_argument('--revision', default=subprocess.check_output(['git','rev-parse','--short','HEAD'],cwd=root,text=True).strip())
args = parser.parse_args()
run = json.loads(args.benchmark.read_text())
stats = run['all']

def figure(path, label):
    mime = 'png' if path.suffix == '.png' else 'jpeg'
    data = base64.b64encode(path.read_bytes()).decode()
    return f'<figure><img alt="{label}" src="data:image/{mime};base64,{data}"><figcaption>{label}</figcaption></figure>'

def screen(version, name, label):
    return figure(out/'playwright'/version/'video'/(name+'.jpg'), label)

report = f"""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Basalt Court • Internal review</title>
<style>
body{{background:#0c1521;color:#e2eaf3;font:17px/1.55 system-ui;margin:4vw auto;width:min(1400px,92vw)}}
small,h2{{color:#efc681}}p{{max-width:78ch}}h1{{font:clamp(40px,6vw,82px) Georgia;margin:.1em 0}}
h2{{margin:1.5em 0 .4em;font:34px Georgia}}img{{width:100%;display:block}}
section{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}}
figure{{margin:0}}figcaption{{margin:8px 0 12px;color:#afbed0;font-size:14px}}
strong{{color:#77e6e8}}@media(max-width:750px){{section{{grid-template-columns:1fr}}}}
</style><small>EMBERVEIL FRACTURE &nbsp; / &nbsp; PRIVATE DEVELOPMENT &nbsp; / &nbsp; {html.escape(args.revision)}</small>
<h1>Basalt Court</h1>
{screen('v014','Vael5','Dominion 5v5 · Vael · Chrome at 1280 × 720')}
<h2>First contact</h2>
<p>Check whether allies obstruct the reticle and whether the two approaches are distinct. Cyan crosses identify allies and red chevrons mark opponents. Compare the healer view with the ranged view.</p>
<section>{screen('v014','Sera5-approach','Sera · healer')}{screen('v014','Tala5-approach','Tala · damage')}</section>
<h2>Where to stop</h2>
<p>At five seconds, both outer roles were already down in the straight-ahead capture. Releasing forward about 3 m short of the ring kept both alive through eight seconds in a second run. Tala still has an ally across her sightline. Would you move left or right?</p>
<section>{screen('v014','Tala5-stage','Tala · second line at 5 s')}{screen('v014','Sera5-stage','Sera · second line at 5 s')}</section>
<h2>From the baseline to this build</h2>
<p>Scripted play with the same inputs. Encounter timing and character positions vary. The 6v6 sample is a stress test.</p><section>"""
for view in ['lobby','Vael5','Tala5','Sera5','Vael6']:
    for version in ['v013','v014']:
        report += screen(version, view, version+' · '+view)
report += """</section><h2>Vael in Blender</h2>
<p>Separate rig study. The browser retains the baseline asset. Compare shield coverage and cape motion. Inspect the shoulder and knee edges. These stills cannot establish motion quality through a full clip.</p><section>"""
for pose in ['Guard','Run']:
    for folder, title in [('vael-reference-013','Reference'),('vael-brace-014','Revised')]:
        report += figure(out/'review-lod'/folder/'tiers'/f'LOD0-{pose}.png', title+' · '+pose)
gpu = 'unavailable' if stats['gpu'] is None else f"{stats['gpu']:.3f} ms"
report += f"""</section><h2>Frame pacing · {run['size']}v{run['size']}</h2>
<p>Separate uncapped headless Chrome run, one scripted player plus bots, 1280 × 720. {html.escape(run['renderer'])}</p>
<p>{stats['seconds']:.2f} seconds and {stats['frames']:,} frames. <strong>{stats['fps']:.1f} callbacks per second,
{stats['p95']:.2f} ms P95, {stats['p99']:.2f} ms P99, {stats['maxMs']:.2f} ms worst.</strong>
{stats['over4']:,} intervals exceeded 4.17 ms. {stats['over16']:,} exceeded 16.67 ms.</p>
<p>Median CPU render time {stats['cpu']:.2f} ms. Median GPU scene and hands time {gpu}.
Peak submissions reached {stats['maxCalls']} calls and {stats['maxTris']:,} triangles.
Display latency and delivered monitor frames are unmeasured.</p>
<h2>Human review pending</h2><p>After a side swap, ask each player what caused their first death,
how they chose their return route and whether they want another round. Collect exports with consent.</p></html>"""
args.destination.write_text(report,encoding='utf8')
