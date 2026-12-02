"""cyberxLA social graphic renderer (approved house style, Nov 2026).

Usage:
  python3 templates/brand.py spec.json OUTDIR

spec.json is a list of boards:
  {"name": "auto-20261201-mfa", "size": "ig|reel|x|gbp",
   "theme": "dark|bone|lime", "eyebrow": "OPTIONAL CAPS LABEL",
   "body": "<div class=\\"h\\" style=\\"font-size:128px\\">Line<br><span class=\\"chip\\">Punchline.</span></div>",
   "foot": "Optional small line at the bottom", "dm": true, "count": "1/5"}
  "dm": true prints DM 'CYBER' to get started. (just DM 'CYBER' on reels);
  "dm": " for a free audit." prints that ending instead.

Building blocks you can use inside "body":
  <div class="h" style="font-size:NNNpx">Headline<br>...</div>   big bold headline
  <span class="chip">Text</span>                                 highlight that hugs the words on each line
                                                                 (no empty lime space; margin on a chip is ignored)
  <div class="sub">Plain line under the headline</div>
  <div class="rows"><div class="row"><div class="lab">LABEL</div><div class="val">Value</div></div>...</div>
  <div class="pills"><div class="pill">WORD</div>...</div>

Reels: render 3 "reel" boards, then:
  python3 templates/brand.py --reel OUT/a.png OUT/b.png OUT/c.png videos/name.mp4
"""
import json, os, subprocess, sys

INK, BONE, LIME = "#111315", "#E3E7E6", "#D6FF3F"
SIZES = {"ig": (1080, 1350), "reel": (1080, 1920), "x": (1600, 900), "gbp": (1600, 1200)}
THEMES = {
    "dark": dict(bg=INK, fg=BONE, mute="#A3A9AF", eyebrow=LIME, chipbg=LIME, chipfg=INK, line=BONE),
    "bone": dict(bg=BONE, fg=INK, mute="#565B60", eyebrow="#565B60", chipbg=LIME, chipfg=INK, line=INK),
    "lime": dict(bg=LIME, fg=INK, mute=INK, eyebrow=INK, chipbg=INK, chipfg=LIME, line=INK),
}


def page(b):
    w, h = SIZES[b["size"]]
    T = THEMES[b.get("theme", "dark")]
    pad = "180px 80px 420px" if b["size"] == "reel" else "72px"
    eyebrow = f'<div class="eyebrow">{b["eyebrow"]}</div>' if b.get("eyebrow") else ""
    dm = ""
    if b.get("dm"):
        tail = b["dm"] if isinstance(b["dm"], str) else ("" if b["size"] == "reel" else " to get started.")
        dm = '<div class="dm">DM ‘<span>CYBER</span>’' + tail + "</div>"
    foot = f'<div class="foot">{b["foot"]}</div>' if b.get("foot") else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;background:{T['bg']};color:{T['fg']};font-family:'Inter',sans-serif}}
.root{{width:{w}px;height:{h}px;padding:{pad};display:flex;flex-direction:column;justify-content:space-between}}
.top{{display:flex;justify-content:space-between;align-items:baseline;font-size:27px;font-weight:700;letter-spacing:0.05em}}
.logo{{font-size:39px;font-weight:800;letter-spacing:-0.02em}}
.logo b{{color:{LIME};font-weight:800;-webkit-text-stroke:1px {INK}}}
.count{{color:{T['mute']}}}
.mid{{display:flex;flex-direction:column;gap:44px}}
.eyebrow{{font-size:30px;font-weight:700;letter-spacing:0.08em;color:{T['eyebrow']}}}
.h{{font-weight:800;letter-spacing:-0.04em;line-height:0.97}}
.chip{{display:inline;background:{T['chipbg']};color:{T['chipfg']};padding:0 .16em .06em;border-radius:.13em;line-height:1.17;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.sub{{font-size:46px;font-weight:700;line-height:1.15;letter-spacing:-0.01em}}
.foot{{font-size:34px;font-weight:600;line-height:1.25;color:{T['mute']}}}
.rows{{display:flex;flex-direction:column}}
.row{{border-top:5px solid {T['line']};padding:26px 0 24px;display:flex;flex-direction:column;gap:10px}}
.lab{{font-size:30px;font-weight:700;letter-spacing:0.08em;color:{T['mute']}}}
.val{{font-size:{70 if b['size'] == 'reel' else 62}px;font-weight:800;letter-spacing:-0.04em;line-height:1.02}}
.pills{{display:flex;flex-wrap:wrap;gap:16px}}
.pill{{font-size:26px;font-weight:700;letter-spacing:0.06em;border:3px solid {T['line']};border-radius:999px;padding:14px 28px}}
.dm{{font-size:{44 if b['size'] == 'reel' else 36}px;font-weight:600;color:{T['fg']}}}
.dm span{{background:{T['chipbg']};color:{T['chipfg']};padding:0 6px 3px;border-radius:7px}}
</style></head><body><div class="root">
<div class="top"><span class="logo">cyber<b>x</b>LA</span><span class="count">{b.get('count', '')}</span></div>
<div class="mid">{eyebrow}{b['body']}</div>
<div style="display:flex;flex-direction:column;gap:18px">{foot}{dm}</div>
</div></body></html>"""


def render(spec_path, out):
    from playwright.sync_api import sync_playwright
    boards = json.load(open(spec_path))
    os.makedirs(out, exist_ok=True)
    problems = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        for b in boards:
            w, h = SIZES[b["size"]]
            hp = os.path.join(out, b["name"] + ".html")
            open(hp, "w").write(page(b))
            pg = br.new_page(viewport={"width": w, "height": h})
            pg.goto("file://" + os.path.abspath(hp))
            pg.wait_for_timeout(150)
            bad = pg.evaluate(
                "document.querySelector('.root').scrollHeight>%d||[...document.querySelectorAll('.mid *')].some(e=>e.getBoundingClientRect().right>%d)" % (h, w - 60))
            if bad:
                problems.append(b["name"])
            pg.screenshot(path=os.path.join(out, b["name"] + ".png"))
            pg.close()
        br.close()
    print("rendered", len(boards), "overflow:", problems or "none")
    return problems


def reel(frames, dest):
    a = []
    for f in frames:
        a += ["-loop", "1", "-t", "3", "-i", f]
    a += ["-f", "lavfi", "-t", "9", "-i", "anullsrc=r=44100:cl=stereo"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a, "-filter_complex",
                    "[0][1][2]concat=n=3:v=1:a=0,format=yuv420p,fps=30[v]", "-map", "[v]", "-map", "3",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-shortest",
                    "-movflags", "+faststart", dest], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "--reel":
        reel(sys.argv[2:5], sys.argv[5])
    else:
        sys.exit(1 if render(sys.argv[1], sys.argv[2]) else 0)
