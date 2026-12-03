#!/usr/bin/env python3
"""Build the 5-slide script'd video deck as ONE self-contained HTML file (fonts and logo embedded, works offline).

Save this file as  tools/build_video_deck.py  inside the script-d repository, then run from the repository root:

    python3 tools/build_video_deck.py            # writes deliverables/video/script-d-video-deck.html
    python3 tools/build_video_deck.py --pdf      # also writes a PDF copy (needs: pip install playwright && playwright install chromium)

Open the HTML file in Firefox or Chrome, press F11 for full screen, and move with the arrow keys / space.

Keys while presenting
    Right / Space / PageDown   next slide        Left / PageUp   previous slide      Home / End   first / last
    F                          full screen
    R                          rehearsal mode ON/OFF: shows the "show this file" cues, the camera zone and a timer
    T                          (rehearsal mode) start / stop the timer;  0 resets it
Rehearsal mode is hidden by default, so nothing extra appears in the recording.

Brand sources, all read from the repository:  brand/header-logo.png, scriptd/static/fonts/*.woff2
Palette: ink #1B2A4A, paper #FBFAF6, rules #BFD1E6, red pen #C0392B (script'd brand) and heading teal #0F4761 (the plan PDFs).
"""
from __future__ import annotations

import argparse
import base64
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------------------------------------------------
# Facts. Every number below comes from the repository (report, PLAN.md v1.1, status log, expenditure statement).
# Edit here if a number changes; the slides are rebuilt from these values.
# ---------------------------------------------------------------------------------------------------------------------
SPI_POINTS = [  # (label, SPI, note)  from the report, section (e) table; the 27 Nov value is the close-of-day figure
    ("13 Nov", 0.31, "lost day"),
    ("14 Nov", 0.68, ""),
    ("18 Nov", 0.79, "update #1"),
    ("23 Nov", 0.97, "update #2"),
    ("26 Nov", 0.90, ""),
    ("27 Nov", 0.93, "final"),
]
CASH_ACTUAL, CASH_BASELINE = 1950, 6900
EFFORT_ACTUAL, EFFORT_BASELINE = 67.7, 105.5
PRINT_ACTUAL = 1400          # actual UAT printing (expenditure statement)
CONTINGENCY = 900            # 15% of the 6,000 base estimate

# Slide 4 handover wording. The repository transfer has NOT happened yet (docs/handover-record.md).
# Rebuild with --handover-done once it has, and the slide will say so.
HANDOVER_PENDING = ("Repository, README and user guide, schedule and budget workbooks, report. "
                    "Handover record is ready; the repository transfer happens at submission (T52).")
HANDOVER_DONE = ("Repository, README and user guide, schedule and budget workbooks, report. "
                 "Repository transferred to the lecturer; recorded in the handover record.")

# Target end time (seconds) of each slide, from the examiner guide time bands.
BAND_ENDS = [45, 90, 195, 240, 300]


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def font_face(family: str, weight: int, file: str) -> str:
    p = REPO / "scriptd" / "static" / "fonts" / file
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
            f"src:url(data:font/woff2;base64,{b64(p)}) format('woff2');}}")


def money(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------------------------------------------------------------
# SPI chart (inline SVG, so it needs no library)
# ---------------------------------------------------------------------------------------------------------------------
def spi_chart() -> str:
    W, H, L, R, T, B = 600, 400, 58, 24, 28, 74
    lo, hi = 0.2, 1.05
    n = len(SPI_POINTS)

    def x(i): return L + 26 + i * (W - L - R - 52) / (n - 1)
    def y(v): return T + (hi - v) * (H - T - B) / (hi - lo)

    g = []
    for v in (0.4, 0.6, 0.8, 1.0):
        g.append(f'<line x1="{L}" y1="{y(v):.1f}" x2="{W-R}" y2="{y(v):.1f}" stroke="#BFD1E6" stroke-width="1.5"/>')
        g.append(f'<text x="{L-10}" y="{y(v)+5:.1f}" text-anchor="end" class="ax">{v:.1f}</text>')
    # thresholds from PLAN.md section 11.1: below 0.90 act the same day, below 0.80 tell the lecturer
    g.append(f'<line x1="{L}" y1="{y(0.90):.1f}" x2="{W-R}" y2="{y(0.90):.1f}" stroke="#0F4761" stroke-width="2" stroke-dasharray="7 6"/>')
    g.append(f'<text x="{L+8}" y="{y(0.90)-7:.1f}" class="thr">0.90: act the same day</text>')
    g.append(f'<line x1="{L}" y1="{y(0.80):.1f}" x2="{W-R}" y2="{y(0.80):.1f}" stroke="#C0392B" stroke-width="2" stroke-dasharray="7 6"/>')
    g.append(f'<text x="{L+8}" y="{y(0.80)-7:.1f}" class="thr red">0.80: tell the lecturer</text>')

    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, (_, v, _) in enumerate(SPI_POINTS))
    g.append(f'<polyline points="{pts}" fill="none" stroke="#1B2A4A" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>')
    for i, (lab, v, note) in enumerate(SPI_POINTS):
        last = i == n - 1
        g.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="{9 if last else 6.5}" fill="{"#1B2A4A" if last else "#FBFAF6"}" stroke="#1B2A4A" stroke-width="3.5"/>')
        dy = -16 if i not in (4,) else 30   # keep the 0.90 label clear of the line
        lx, anc = (x(i) + 14, "start") if i == 0 else (x(i), "middle")
        g.append(f'<text x="{lx:.1f}" y="{y(v)+(5 if i == 0 else dy):.1f}" text-anchor="{anc}" class="val{" big" if last else ""}">{v:.2f}</text>')
        g.append(f'<text x="{x(i):.1f}" y="{H-B+26}" text-anchor="middle" class="ax">{lab}</text>')
        if note:
            g.append(f'<text x="{x(i):.1f}" y="{H-B+52}" text-anchor="middle" class="hand">{note}</text>')
    return (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Schedule performance index from 13 to 27 November">{"".join(g)}</svg>')


# ---------------------------------------------------------------------------------------------------------------------
# Slides
# ---------------------------------------------------------------------------------------------------------------------
def frame(n: int, total: int, title: str, band: str, body: str, cue: str) -> str:
    return f'''
<section class="slide" data-n="{n}">
  <header class="top">
    <img class="logo" src="data:image/png;base64,%%LOGO%%" alt="script'd">
    <div class="doc"><span>SYE3104 Software Project Management</span><b>Individual presentation</b></div>
  </header>
  <div class="titlebar"><h1>{title}</h1><span class="stamp">{band}</span></div>
  <div class="body">{body}</div>
  <div class="cue"><b>Show:</b> {cue}</div>
  <footer class="bottom"><span>script&rsquo;d &nbsp;|&nbsp; Uganda Christian University, Advent 2026</span>
  <span class="pg">Page {n} of {total}</span></footer>
</section>'''


def slide1() -> str:
    body = '''
<div class="cols c1">
  <div class="rows">
    <div class="row"><div class="lab">Problem</div><p>Lecturers still mark objective tests by hand: slow work and late feedback.</p></div>
    <div class="row"><div class="lab">script&rsquo;d</div><p>A web app where lecturers set tests and students take them. Marking is automatic, against one marking guide.</p></div>
    <div class="row"><div class="lab">Approved deliverable</div><p>The working app, plus the plan, schedule, budget and report. Charter approved <b>13 Nov</b>.</p></div>
    <div class="row"><div class="lab">My role</div><p>Sole project manager and developer.</p></div>
  </div>
  <div class="card stat">
    <div class="lab">Success criterion</div>
    <div class="num">300 / 300</div>
    <p>items agree with hand-marking: <b>100%</b> agreement, tested on 30 submissions (19 Nov).</p>
    <div class="hand">one measurable target, met</div>
  </div>
</div>'''
    return frame(1, 5, "Purpose, scope and ownership", "0:00&ndash;0:45", body,
                 "the app (30-second demo), then PLAN.md &sect;1.6")


def slide2() -> str:
    body = f'''
<div class="cols c2">
  <div class="card">
    <div class="lab">Deliverable-based WBS &middot; 16 packages (minimum 8)</div>
    <ul class="tree">
      <li><b>1</b> Project management deliverables <i>6</i></li>
      <li><b>2</b> script&rsquo;d application v1.0 <i>8</i></li>
      <li><b>3</b> Change management <i>2</i></li>
    </ul>
  </div>
  <div class="card">
    <div class="lab">One dependency: the critical path</div>
    <div class="chain">
      <div class="step"><b>Marking engine</b><small>T22</small></div><span class="arr">&rarr;</span>
      <div class="step"><b>User testing</b><small>T43</small></div><span class="arr">&rarr;</span>
      <div class="step"><b>Acceptance</b><small>T45</small></div>
    </div>
    <p class="sm">Marking must work before user testing, and testing before acceptance. Slip any one and the end date moves.</p>
  </div>
</div>
<div class="cols c3">
  <div class="card"><div class="lab">Effort baseline</div><div class="num s">97.5 h</div><p class="sm">Unpaid, but tracked: it uses up capacity. v1.1 after approved changes: 105.5 h.</p></div>
  <div class="card"><div class="lab">Cash: printing only</div><div class="num s">UGX 6,900</div><p class="sm">6,000 printing + 15% contingency (900). Contingency covers price or page-count surprises.</p></div>
  <div class="card"><div class="lab">Reserve</div><div class="num s">6 h + UGX 6,000</div><p class="sm">Released only by an approved change.</p></div>
</div>'''
    return frame(2, 5, "Baseline plan", "0:45&ndash;1:30", body,
                 "script-d_Schedule.xlsx (Gantt sheet), script-d_Budget.xlsx")


def slide3() -> str:
    body = f'''
<div class="cols c4">
  <div class="card chart"><div class="lab">Schedule performance index (SPI) against the baseline</div>{spi_chart()}</div>
  <div class="rows tight">
    <div class="row"><div class="lab">13 Nov: lost a day</div><p>SPI fell to 0.31. I kept the baseline visible, used the 6 h reserve and dropped optional T28.</p></div>
    <div class="row"><div class="lab">Two progress updates</div><p>19 Nov and 24 Nov: actual work and spend against the baseline.</p></div>
    <div class="row"><div class="lab">One issue in full: CR-03</div><p>Course units, built <b>before</b> the lecturer decided: risk R09 triggered. CR-04 and CR-05 waited for the decision. Approved 20 Nov; baseline v1.1 lifted effort from 97.5 h to 105.5 h.</p></div>
    <div class="hand big">A process only helps if I follow it under pressure.</div>
  </div>
</div>'''
    return frame(3, 5, "Execution and control", "1:30&ndash;3:15", body,
                 "Progress/EVM sheet, docs/change-log.md, docs/status-log.md")


def slide4(handover_done: bool) -> str:
    cash_pct = CASH_ACTUAL / CASH_BASELINE * 100
    eff_pct = EFFORT_ACTUAL / EFFORT_BASELINE * 100
    body = f'''
<div class="cols c5">
  <div class="rows">
    <div class="row"><div class="lab">Accepted</div><p>By the lecturer, <b>verbally</b>, at user testing on 27 Nov. There is no signature, and I am not claiming one.</p></div>
    <div class="row"><div class="lab">Handed over</div><p>{HANDOVER_DONE if handover_done else HANDOVER_PENDING}</p></div>
    <div class="row"><div class="lab">What I learned</div><p>Decide before building. Never move the baseline to hide variance.</p></div>
  </div>
  <div class="card bars">
    <div class="lab">Actual against baseline</div>
    <div class="bar"><div class="bl"><b>Cash</b><span>UGX {money(CASH_ACTUAL)} of {money(CASH_BASELINE)}</span></div>
      <div class="track"><div class="fill" style="width:{cash_pct:.1f}%"></div></div></div>
    <div class="bar"><div class="bl"><b>Effort</b><span>{EFFORT_ACTUAL} h of {EFFORT_BASELINE} h</span></div>
      <div class="track"><div class="fill" style="width:{eff_pct:.1f}%"></div></div></div>
    <p class="sm">Final SPI 0.93 &middot; CPI 1.45. Estimates were generous, so CPI flatters me; I read it with the task log.</p>
  </div>
</div>'''
    return frame(4, 5, "Closure and learning", "3:15&ndash;4:00", body,
                 "docs/expenditure-statement.md, docs/lessons-learned.md")


def slide5() -> str:
    doubled = PRINT_ACTUAL * 2
    forecast = CASH_ACTUAL + PRINT_ACTUAL
    headroom = CASH_BASELINE - forecast
    body = f'''
<div class="cols c6">
  <div class="card calc">
    <div class="lab">The arithmetic</div>
    <table>
      <tr><td>Printing so far (actual)</td><td>UGX {money(PRINT_ACTUAL)}</td></tr>
      <tr><td>Doubled</td><td>UGX {money(doubled)} <i>(+{money(PRINT_ACTUAL)})</i></td></tr>
      <tr><td>Cash forecast</td><td>UGX {money(forecast)}</td></tr>
      <tr><td>Cost baseline</td><td>UGX {money(CASH_BASELINE)}</td></tr>
      <tr class="hl"><td>Headroom left</td><td>UGX {money(headroom)}</td></tr>
    </table>
    <p class="sm">The rise is more than the UGX {CONTINGENCY} contingency, but the forecast stays well inside the baseline. The UGX 6,000 reserve is untouched.</p>
  </div>
  <ol class="steps">
    <li><b>Recalculate</b> the printing line and the total forecast.</li>
    <li><b>Compare</b> the rise with the contingency and the unspent baseline.</li>
    <li><b>Absorb it</b>, and print fewer copies or use digital ones.</li>
    <li><b>If the baseline were at risk,</b> take options to the lecturer before spending.</li>
    <li><b>Record</b> the decision in the budget reserve log and the expenditure statement.</li>
  </ol>
</div>
<div class="closer">Assess the impact &middot; decide before spending &middot; keep the record honest.</div>'''
    return frame(5, 5, "Proposed problem: printing cost doubles", "4:00&ndash;5:00", body,
                 "script-d_Budget.xlsx (reserve log), docs/expenditure-statement.md. Backup scenario: two working days lost")


# ---------------------------------------------------------------------------------------------------------------------
CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#1B2A4A;--soft:#4A5A7A;--paper:#FBFAF6;--rule:#BFD1E6;--margin:#E3A3A3;--red:#C0392B;--teal:#0F4761;--desk:#E8E3D8;--sticky:#E9EEF6}
html,body{height:100%;background:var(--desk);overflow:hidden;font-family:'Lora',Georgia,serif;color:var(--ink)}
#stage{position:absolute;left:50%;top:50%;width:1280px;height:720px;transform-origin:center center;box-shadow:0 8px 30px rgba(27,42,74,.18)}
.slide{position:absolute;inset:0;display:none;background-color:var(--paper);
  background-image:repeating-linear-gradient(to bottom,transparent 0,transparent 35px,rgba(191,209,230,.45) 35px,rgba(191,209,230,.45) 36px);background-position:0 12px;overflow:hidden}
.slide.on{display:block}
.top{position:absolute;left:56px;right:56px;top:20px;height:64px;display:flex;justify-content:space-between;align-items:flex-start;border-bottom:1.5px solid var(--rule)}
.logo{height:58px}
.doc{display:flex;flex-direction:column;align-items:flex-end;font-size:14px;color:var(--soft);line-height:1.35;padding-top:18px}
.doc b{color:var(--ink);font-weight:600}
.titlebar{position:absolute;left:56px;right:56px;top:100px;display:flex;justify-content:space-between;align-items:center}
h1{font-weight:400;font-size:42px;color:var(--teal);line-height:1.1}
.stamp{font-weight:600;letter-spacing:.08em;font-size:15px;color:var(--ink);border:2.5px solid var(--ink);border-radius:4px;padding:3px 14px;transform:rotate(-1.5deg);opacity:.9;white-space:nowrap}
.body{position:absolute;left:56px;right:56px;top:170px;height:420px}
.bottom{position:absolute;left:56px;right:56px;bottom:22px;height:34px;border-top:1.5px solid var(--rule);display:flex;font-size:13px;color:var(--soft);padding-top:8px}
.bottom .pg{margin-left:auto;margin-right:290px}
.lab{font-size:14px;letter-spacing:.09em;text-transform:uppercase;font-weight:600;color:var(--teal);margin-bottom:8px}
p{font-size:23px;line-height:1.38;color:var(--ink)}
p.sm{font-size:17px;line-height:1.38;color:var(--soft);margin-top:8px}
.hand{font-family:'Caveat',cursive;font-weight:600;color:var(--red);font-size:24px;line-height:1.1}
.hand.big{font-size:30px;margin-top:6px}
.card{background:rgba(255,253,248,.94);border:1.5px solid var(--rule);border-radius:6px;padding:16px 20px;box-shadow:0 1px 2px rgba(0,0,0,.06),0 6px 16px rgba(27,42,74,.08)}
.num{font-weight:600;font-size:64px;line-height:1;color:var(--ink);margin:6px 0 10px;white-space:nowrap}
.num.s{font-size:38px;margin:2px 0 6px}
.cols{display:grid;gap:22px;height:100%}
.c1{grid-template-columns:1fr 410px}.c2{grid-template-columns:480px 1fr;height:205px}
.c3{grid-template-columns:repeat(3,1fr);margin-top:18px;height:185px}
.c4{grid-template-columns:600px 1fr}.c5{grid-template-columns:1fr 420px}.c6{grid-template-columns:560px 1fr;height:340px}
.rows{display:flex;flex-direction:column;gap:18px}.rows.tight{gap:11px}.rows.tight p{font-size:20px}
.row{border-left:4px solid var(--margin);padding-left:16px}
.stat{align-self:start}.bars{align-self:start}
.tree{list-style:none;font-size:20px}.tree li{display:flex;gap:12px;padding:5px 0;border-bottom:1px dotted var(--rule)}
.tree li b{color:var(--teal);width:18px}.tree li i{margin-left:auto;font-style:normal;font-weight:600;color:var(--ink)}
.chain{display:flex;align-items:center;gap:10px;margin:6px 0}
.step{flex:1;text-align:center;border:2.5px solid var(--ink);border-radius:4px;padding:8px 6px;transform:rotate(-.8deg)}
.step b{display:block;font-size:20px}.step small{font-size:14px;color:var(--soft);letter-spacing:.06em}
.arr{font-size:28px;color:var(--teal)}
.chart svg{display:block;width:100%;height:auto}
.chart{padding:12px 14px}
svg text{font-family:'Lora',serif}
.ax{font-size:15px;fill:#4A5A7A}.val{font-size:17px;font-weight:600;fill:#1B2A4A}.val.big{font-size:24px}
.thr{font-size:14px;fill:#0F4761;font-weight:600}.thr.red{fill:#C0392B}
svg text.hand{font-family:'Caveat',cursive;font-weight:600;font-size:21px;fill:#C0392B}
.bar{margin:10px 0 18px}.bl{display:flex;justify-content:space-between;font-size:20px;margin-bottom:6px}.bl span{color:var(--soft);font-size:18px}
.track{height:26px;border:2px solid var(--ink);border-radius:3px;background:rgba(191,209,230,.35);overflow:hidden}
.fill{height:100%;background:var(--ink)}
.calc table{width:100%;border-collapse:collapse;font-size:22px;margin-top:2px}
.calc td{padding:7px 0;border-bottom:1px solid var(--rule)}.calc td:last-child{text-align:right;font-weight:600}.calc i{font-weight:400;color:var(--red);font-style:normal}
.calc tr.hl td{font-weight:600;color:var(--teal);border-bottom:2px solid var(--teal)}
.steps{list-style:none;counter-reset:s;display:flex;flex-direction:column;gap:10px}
.steps li{counter-increment:s;font-size:21px;line-height:1.3;padding-left:46px;position:relative}
.steps li::before{content:counter(s);position:absolute;left:0;top:-1px;width:32px;height:32px;border:2.5px solid var(--ink);border-radius:50%;text-align:center;font-weight:600;font-size:17px;line-height:27px}
.closer{position:absolute;left:0;bottom:0;width:980px;font-weight:600;font-size:24px;color:var(--teal);border-top:2.5px solid var(--teal);padding-top:10px}
/* rehearsal mode: cues, camera zone and timer; hidden unless R is pressed */
.cue,.camzone,#timer{display:none}
body.rehearse .cue{display:block;position:absolute;left:56px;bottom:62px;font-family:'Caveat',cursive;font-size:24px;background:#FFF3A6;padding:3px 14px;box-shadow:1px 1px 3px rgba(0,0,0,.25);transform:rotate(-.6deg);max-width:960px}
body.rehearse .camzone{display:block;position:absolute;right:20px;bottom:14px;width:220px;height:124px;border:2px dashed var(--red);color:var(--red);font:600 18px 'Caveat';text-align:center;line-height:124px;z-index:5}
body.rehearse #timer{display:block;position:fixed;left:50%;transform:translateX(-50%);top:6px;z-index:9;background:var(--ink);color:#fff;font:600 20px 'Lora';padding:6px 14px;border-radius:4px}
#timer.late{background:var(--red)}
@media print{
  @page{size:1280px 720px;margin:0}
  html,body{overflow:visible;background:none}
  #stage{position:static;transform:none!important;box-shadow:none;width:1280px;height:auto}
  .slide{display:block!important;position:relative;width:1280px;height:720px;page-break-after:always;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .cue,.camzone,#timer{display:none!important}
}
"""

JS = r"""
const slides=[...document.querySelectorAll('.slide')],stage=document.getElementById('stage'),timer=document.getElementById('timer');
const ENDS=%%ENDS%%;let cur=0,t0=null,acc=0,run=false;
function fit(){const s=Math.min(innerWidth/1280,innerHeight/720);stage.style.transform=`translate(-50%,-50%) scale(${s})`}
function show(i){cur=Math.max(0,Math.min(slides.length-1,i));slides.forEach((s,k)=>s.classList.toggle('on',k===cur));history.replaceState(null,'','#'+(cur+1));tick()}
function fmt(s){s=Math.floor(s);return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')}
function tick(){const e=acc+(run?(Date.now()-t0)/1000:0);timer.textContent=fmt(e)+'  /  slide '+(cur+1)+' ends '+fmt(ENDS[cur])+(run?'':'  (paused)');timer.classList.toggle('late',e>ENDS[cur])}
setInterval(tick,250);
addEventListener('resize',fit);
addEventListener('keydown',e=>{
  const k=e.key;
  if(['ArrowRight',' ','PageDown','Enter'].includes(k)){e.preventDefault();show(cur+1)}
  else if(['ArrowLeft','PageUp','Backspace'].includes(k)){e.preventDefault();show(cur-1)}
  else if(k==='Home')show(0);else if(k==='End')show(slides.length-1);
  else if(k==='f'||k==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}
  else if(k==='r'||k==='R'){document.body.classList.toggle('rehearse')}
  else if((k==='t'||k==='T')&&document.body.classList.contains('rehearse')){if(run){acc+=(Date.now()-t0)/1000;run=false}else{t0=Date.now();run=true}}
  else if(k==='0'){acc=0;t0=Date.now()}
});
addEventListener('click',e=>{show(e.clientX>innerWidth/2?cur+1:cur-1)});
fit();show((parseInt(location.hash.slice(1))||1)-1);
"""


def build(handover_done: bool) -> str:
    slides = "".join([slide1(), slide2(), slide3(), slide4(handover_done), slide5()])
    fonts = "".join([font_face("Lora", 400, "lora-400.woff2"), font_face("Lora", 600, "lora-600.woff2"),
                     font_face("Caveat", 600, "caveat-600.woff2"), font_face("Caveat", 700, "caveat-700.woff2")])
    logo = b64(REPO / "brand" / "header-logo.png")
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>script&rsquo;d: video presentation</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>{fonts}{CSS}</style></head><body>
<div id="timer"></div>
<div id="stage">{slides}<div class="camzone">camera</div></div>
<script>{JS.replace("%%ENDS%%", str(BAND_ENDS))}</script></body></html>'''
    return html.replace("%%LOGO%%", logo)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(REPO / "deliverables" / "video"), help="output folder")
    ap.add_argument("--pdf", action="store_true", help="also write a PDF copy (needs playwright + chromium)")
    ap.add_argument("--handover-done", action="store_true", help="say on slide 4 that the repository has been transferred")
    a = ap.parse_args()

    for need in ("brand/header-logo.png", "scriptd/static/fonts/lora-400.woff2", "scriptd/static/fonts/caveat-600.woff2"):
        if not (REPO / need).exists():
            raise SystemExit(f"Missing {need}. Run this script from a full clone of the script-d repository (tools/ folder).")

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    html_path = out / "script-d-video-deck.html"
    html_path.write_text(build(a.handover_done), encoding="utf-8")
    print(f"Wrote {html_path}  ({html_path.stat().st_size // 1024} KB)")

    if a.pdf:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise SystemExit("PDF needs playwright:  pip install playwright && playwright install chromium")
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": 1280, "height": 720})
            pg.goto(html_path.as_uri())
            pg.emulate_media(media="print")
            pdf = out / "script-d-video-deck.pdf"
            pg.pdf(path=str(pdf), width="1280px", height="720px", print_background=True)
            br.close()
        print(f"Wrote {pdf}")
    print("Open the HTML in Firefox/Chrome, press F11, then R for rehearsal mode.")


if __name__ == "__main__":
    main()
