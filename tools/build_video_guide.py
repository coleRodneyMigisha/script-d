#!/usr/bin/env python3
"""Build the script'd video recording guide (OBS Studio on Ubuntu) in the script'd document look.

Save this file as  tools/build_video_guide.py  inside the script-d repository, then run from the repository root:

    python3 tools/build_video_guide.py

It writes deliverables/video/video-recording-guide.md and, if pandoc and LibreOffice (soffice) are installed,
turns it into a branded .docx and .pdf with the same pipeline the repository already uses (brand/README.md):
    pandoc  ->  brand/brand_docx.py (logo header, page-numbered footer)  ->  soffice --convert-to pdf
If a tool is missing the script says which command to run by hand.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "deliverables" / "video"

GUIDE = r"""
# script'd: video recording guide

Record the five-minute presentation on Ubuntu with **OBS Studio**: your face, your voice, the five slides and a short live demo of the app, in one file. Follow the steps in order. Each step says what you should see afterwards and what to do if you do not.

## 0. What the examiner asked for

| Requirement | Source | What it means for you |
|---|---|---|
| 5-minute video **of yourself** explaining the project | Examiner guide, instruction for students | Your face must be on screen (a small camera box is enough). A screen-only recording is not enough. |
| Time bands 0:00-0:45, 0:45-1:30, 1:30-3:15, 3:15-4:00, 4:00-5:00 | Examiner guide | One slide per band. The deck has exactly five slides. |
| Upload to YouTube, **email the link** to the examiner | Examiner guide | Upload as **Unlisted**, test the link in a private window, then email it. |
| Deadline: **Friday 11:59 PM** | Examiner guide | Aim to finish a day early. Uploads and YouTube processing take time. |

Your script is paced at about 4:45, so you have about 15 seconds of slack. The product demo uses that slack: keep it to **20 seconds at most** (section 7).

## 1. Why OBS Studio

OBS Studio is free, open source and the standard tool for this job on Ubuntu. It records the screen, your camera and your microphone together, in one file, with the camera as a small box in the corner. The tools that come with Ubuntu (the GNOME screen recorder, Ctrl+Shift+Alt+R) record the screen only, with no camera, so they do not meet the "video of yourself" rule. SimpleScreenRecorder and Kazam can add a camera only awkwardly and do not work well on Wayland.

**Plan A, used in this guide: one scene.** OBS shows your whole screen with your camera in the bottom-right corner. You switch between the slides, the app and your evidence files with **Alt+Tab**, exactly as you would in a live talk. There is nothing to configure per slide, and you need no keyboard shortcuts inside OBS, which matters because global shortcuts usually do not work on Wayland (section 3).

## 2. Install OBS Studio

Open a terminal (Ctrl+Alt+T).

```
sudo apt update
sudo apt install -y software-properties-common ffmpeg v4l-utils
sudo add-apt-repository -y ppa:obsproject/obs-studio
sudo apt update
sudo apt install -y obs-studio
obs --version
```

**You should see** a version number such as `OBS Studio - 30.x`.

If a step fails:

- `Temporary failure resolving` or a timeout: the network is blocking the download (the office WiFi does this). Switch to your phone hotspot and repeat.
- `add-apt-repository: command not found`: you skipped `software-properties-common`; install it and repeat.
- You prefer not to add a PPA: `sudo apt install -y obs-studio` installs Ubuntu's own (older) version. It works for this guide, but menu names can differ slightly.

## 3. Find out whether you run Wayland or Xorg

```
echo $XDG_SESSION_TYPE
```

| Output | Meaning | What changes |
|---|---|---|
| `wayland` | Ubuntu's default. | Add the screen with **Screen Capture (PipeWire)**. A GNOME window asks which screen to share; choose your whole screen. OBS cannot see global keyboard shortcuts, so this guide uses none. |
| `x11` | Classic session. | Add the screen with **Screen Capture (XSHM)** (display capture). |

If the PipeWire source is missing or gives a black picture on Wayland:

```
sudo apt install -y xdg-desktop-portal xdg-desktop-portal-gnome pipewire wireplumber
```

Log out and back in, then try again. If it is still black, log out, click your name, click the gear icon at the bottom right and choose **Ubuntu on Xorg**, then log in and follow the `x11` row. This always works.

## 4. Check your camera

If you use your phone as the camera through DroidCam, **start the DroidCam client and connect the phone first**, then run:

```
v4l2-ctl --list-devices
ls /dev/video*
```

**You should see** your camera listed. A DroidCam virtual camera appears as a `v4l2loopback` device (on your machine it has been `/dev/video14`). Note the name; you pick it in OBS in section 6.

If it is not listed: DroidCam is not connected yet; reconnect and run the commands again. If you get a permissions error in OBS later, run `sudo usermod -aG video $USER`, then log out and in.

## 5. Prepare the room

These small things ruin recordings, so do them now.

1. **Do Not Disturb.** Click the date at the top centre of the screen and switch on **Do Not Disturb**, so no notification slides across the recording. Quit WhatsApp Web, mail and chat tabs.
2. **Screen never blanks.** Settings, **Power**, **Screen Blank**: **Never**. Plug in the charger.
3. **Light** in front of you (a window or lamp facing you), not behind you.
4. **Quiet room**, phone on silent, a headset or a mic close to your mouth if you have one.
5. **Resolution.** If your screen is larger than 1920x1080, that is fine; OBS scales it.

## 6. Set up OBS (once)

Start OBS: press the Super key, type `OBS`, press Enter. If the **Auto-Configuration Wizard** opens, choose **Optimize just for recording**, accept the defaults, and finish.

### 6.1 Video and output settings

Open **File, Settings**.

| Tab | Setting | Value |
|---|---|---|
| Video | Base (Canvas) Resolution | 1920x1080 |
| Video | Output (Scaled) Resolution | 1920x1080 (use 1280x720 if the laptop stutters) |
| Video | Common FPS Values | 30 |
| Output | Output Mode | Simple |
| Output | Recording Path | `~/Videos` (create a folder `script-d` there) |
| Output | Recording Quality | High Quality, Medium File Size |
| Output | Recording Format | **mkv** (it survives a crash; you convert it later, section 11) |
| Output | Encoder | Software (x264) |
| Audio | Desktop Audio | **Disabled** (the app and notifications must not leak into the video) |
| Audio | Mic/Auxiliary Audio | your microphone |

Click **Apply**, then **OK**.

### 6.2 Add the three sources

In the **Sources** box at the bottom, click **+**. Add them in this order, because later sources sit on top.

1. **Screen Capture (PipeWire)** or **Screen Capture (XSHM)** (see section 3). Name it `Screen`. Choose your whole screen.
2. **Video Capture Device (V4L2)**. Name it `Camera`. Pick your camera. Set **Resolution/FPS Type** to **Custom** and **Resolution** to `1280x720`.
3. **Audio Input Capture**. Name it `Mic`. Pick your microphone.

### 6.3 Put the camera in the corner the slides leave empty

The slides keep the bottom-right corner free for exactly this. Right-click `Camera`, **Transform**, **Edit Transform...** and set:

| Field | Value |
|---|---|
| Position X | 1560 |
| Position Y | 873 |
| Size Width | 330 |
| Size Height | 186 |
| Alignment | Top Left |
| Bounding Box Type | No bounds |

If your camera is not 16:9 and looks stretched, set the **Crop** fields in the same window until the face looks natural. Close the window.

### 6.4 Make the microphone sound clean

Right-click `Mic`, **Filters**. Under **Audio/Video Filters** click **+** and add:

1. **Noise Suppression**, method **RNNoise (good quality, more CPU)**.
2. **Gain**, set to +0 dB for now.
3. **Limiter**, default threshold.

Close the window. Speak at your normal presentation volume and watch the **Audio Mixer** meter: the bar should live in the **green and just touch yellow**, never red. If it is too quiet, raise **Gain** by 5 dB at a time; if it touches red, lower the mic volume in Ubuntu Settings, **Sound**, **Input**.

### 6.5 Ten-second test (do not skip)

Click **Start Recording**, say "testing one two three, this is script'd", wait ten seconds, click **Stop Recording**. Open the file in `~/Videos` and check: your face is visible, the screen is sharp, your voice is clear, and there is no hiss or echo. Fix anything now, not after a full take.

## 7. Prepare the product demo (20 seconds)

The demo uses a **fresh demo database**. The seeded assessments are dated relative to the day the database is created, so a fresh one gives you an assessment that is open today. (Your existing database has submissions and old, closed deadlines, and the server refuses late submissions.)

### 7.1 Start the app on fresh data

Open a terminal in the repository root:

```
cd ~/Documents/uniAssignments/year_3_sem_1/spm-proj
mv instance/scriptd.sqlite instance/scriptd.sqlite.keep
source spm_venv/bin/activate
python -m scriptd
```

The `mv` **keeps** your real database under another name instead of deleting it. **You should see** the server start and the demo logins printed. Leave this terminal open (you may minimise it).

If you see `Address already in use`: an old server is running. Find it with `ss -ltnp | grep 5000`, stop it with Ctrl+C in its terminal (or `kill <pid>`), and start again.

### 7.2 Two browser windows, already signed in

| Window | Address | Sign in as | Get it to this page |
|---|---|---|---|
| **Student** (private window: Ctrl+Shift+P) | `http://127.0.0.1:5000` | `student01` / `student-demo` | The course unit **CSC2205 Web Application Development**, with **Web basics check** visible |
| **Lecturer** (normal window) | `http://127.0.0.1:5000` | `lecturer01` / `lecturer-demo` | Choose the unit CSC2205 (use **change** under the tabs), then the **Assessments** tab |

Keeping the two sessions in different windows is what lets you be two people at once. A private window has its own cookies.

### 7.3 The demo, exactly as you will do it

The assessment **Web basics check** has four questions and 6 marks. The correct answers are: **HTTP** (multiple choice), **CSS** (exact text), **True** (true/false), **404** (numeric).

| Seconds | Window | Do | Say (one line) |
|---|---|---|---|
| 0-10 | Student | Open **Web basics check**. Pick HTTP, type CSS, choose True, type 404. Press **Submit**. | "A student answers and submits." |
| 10-20 | Lecturer | **Results**, open **Web basics check**, then click the student's name. | "Marked instantly against one guide: six out of six." |

Do **not** press **Release results** during the demo unless you want to show it; it cannot be undone. Practise this until it takes 20 seconds. To repeat it, stop the server (Ctrl+C), move the database again (`mv instance/scriptd.sqlite instance/scriptd.sqlite.demo1`) and restart.

**Optional (+10 s):** to show the landing page, start in the student window signed out and sign in on camera. It costs about ten seconds, so skip it if your rehearsal runs over.

### 7.4 After you finish recording

Stop the server (Ctrl+C), then put your real database back:

```
mv instance/scriptd.sqlite instance/scriptd.sqlite.demo
mv instance/scriptd.sqlite.keep instance/scriptd.sqlite
```

## 8. Open everything before you record

Use separate windows so Alt+Tab is predictable. Open them in this order, so the order of Alt+Tab is the order you need.

| # | Window | Contents |
|---|---|---|
| 1 | **Deck** | `deliverables/video/script-d-video-deck.html` in Firefox or Chrome. Press **F11** for full screen. Press **Home** to go to slide 1. |
| 2 | **Student** | The private window from section 7.2 |
| 3 | **Lecturer** | The lecturer window from section 7.2 |
| 4 | **Evidence (browser)** | One window, one tab per file. The repository is now public, so you can use `https://github.com/coleRodneyMigisha/script-d/blob/main/` plus the path. Tabs: `PLAN.md` (scroll to section 1.6), `docs/change-log.md`, `docs/status-log.md`, `docs/expenditure-statement.md`, `docs/lessons-learned.md`. If GitHub is slow on your connection, open the same files from your local clone instead. |
| 5 | **Workbooks** | LibreOffice Calc with `deliverables/script-d_Schedule.xlsx` (sheet **Gantt** ready, and another tab on **Progress**) and `deliverables/script-d_Budget.xlsx` |

Open each file **to the exact page you will show**, and zoom the text up (Ctrl and +) until it is easy to read on a video. A file you have to scroll to find wastes ten seconds.

## 9. Rehearse once, with the timer

1. In the deck window press **R**. This turns on **rehearsal mode**: a yellow note under each slide says which file to show, a red dashed box shows where your camera will sit, and a timer appears at the top.
2. Press **T** to start the timer, speak your script, and move with the arrow keys. The timer shows the time and the time that slide should end; it turns red when you are late.
3. Do the demo and the evidence flips as you will in the real take.
4. Press **R** again to switch rehearsal mode **off**. Always check it is off before recording: a rehearsal note in the final video looks careless.

Your cue card (`docs/video-cue-card.pdf`) and spoken script (`docs/video-script.pdf`) stay open or printed beside the screen, off to the side.

## 10. The run of show

| Time | On screen | You do |
|---|---|---|
| 0:00-0:45 | Slide 1, then the demo, then back to slide 1 | Speak the purpose (about 25 seconds). Alt+Tab to Student, then Lecturer for the demo (20 seconds). Alt+Tab to the deck. |
| 0:45-1:30 | Slide 2 | Alt+Tab to Workbooks to show the Gantt for about 8 seconds, then back. |
| 1:30-3:15 | Slide 3 | Show the Progress sheet (about 8 s), `change-log.md` (about 8 s) and `status-log.md` if time allows. Return to the deck for the CR-03 story. |
| 3:15-4:00 | Slide 4 | Show `expenditure-statement.md` for about 6 seconds. |
| 4:00-5:00 | Slide 5 | Stay on the slide. Finish with the one-line takeaway. |

Show **four or five** evidence files in total, not all of them. The slides carry the story; the files are proof.

## 11. Record, check, trim, convert

### 11.1 Record

1. Close the terminal windows you do not need, and check **Do Not Disturb** is on.
2. In OBS click **Start Recording**. Watch for the red dot and the timer at the bottom right.
3. Wait **three seconds** without speaking, then Alt+Tab to the deck (slide 1) and begin.
4. At the end, hold your closing line, wait three seconds, Alt+Tab back to OBS and click **Stop Recording**.

### 11.2 Watch it all the way through

Check: face visible, voice clear, text readable, no notification, no rehearsal note, no wrong window, total length under 5:00. If it is wrong, record again; a second take is normally faster than patching.

### 11.3 Convert and trim

OBS wrote an `.mkv`. Convert it to `.mp4`, which YouTube and every player handle:

```
cd ~/Videos
ffmpeg -i "INPUT.mkv" -c copy script-d-video-raw.mp4
```

To trim the quiet seconds at the start and end (replace the times with yours; the format is hours:minutes:seconds):

```
ffmpeg -ss 00:00:04 -to 00:04:58 -i script-d-video-raw.mp4 -c:v libx264 -crf 20 -c:a aac -b:a 160k script-d-video.mp4
```

This re-encodes, so the cut is exact. Play `script-d-video.mp4` once more. It should be about 100 to 300 MB.

## 12. Upload and send

1. Open `https://studio.youtube.com` and sign in.
2. Click **Create**, **Upload videos**, and choose `script-d-video.mp4`.
3. Title: `SYE3104 individual presentation: script'd (Cole Migisha)`.
4. **Audience**: choose **No, it's not made for kids**.
5. **Visibility**: choose **Unlisted** (anyone with the link can watch; it is not searchable).
6. Wait for the upload to finish and for the **processing** to finish (the 1080p version can take a few more minutes), then click **Save** or **Publish**.
7. Copy the link. Open it in a **private window** to prove it plays without signing in.
8. Email the link to the examiner, from the address and to the address given in your exam instructions. Suggested text:

> **Subject:** SYE3104 practical: individual presentation video (Cole Migisha)
>
> Dear Sir/Madam,
>
> Please find the link to my five-minute individual project presentation for SYE3104: <paste link here>
>
> The video is unlisted. Regards, Cole Migisha

Keep the sent email (screenshot or PDF, with addresses hidden) in `evidence/` for the submission date, as your plan requires.

## 13. Check these facts before you press record

These come from your own records. Saying them correctly is part of the marks.

| Say this | Not this | Why |
|---|---|---|
| Final **SPI 0.93** | 0.87 | 0.87 was the 13:49 interim figure; the saved close-of-day sheet says 0.93. |
| **Verbal** acceptance, no signature | "signed" or "accepted in writing" | The lecturer's sheet carries no signature. |
| Repository transfer **at submission** | "I handed over the repository" | `docs/handover-record.md` says the transfer has not happened. Rebuild the deck with `--handover-done` once it has. |
| Printing doubles: **+UGX 1,400**, forecast **UGX 3,350** against a **UGX 6,900** baseline | "small next to my UGX 900 contingency" | Your spoken script says the rise is small next to the contingency. Doubling the actual UGX 1,400 adds UGX 1,400, which is **more** than the UGX 900 contingency. It is still easily absorbed by the unspent baseline (UGX 3,550 headroom after the rise). The slide shows the correct figures; edit the script line to match. |
| Effort **67.7 h** against **105.5 h**; cash **UGX 1,950** against **UGX 6,900** | | Closing figures in the expenditure statement. |

## 14. When something goes wrong

| Problem | Fix |
|---|---|
| Black screen in `Screen` (Wayland) | Install the portal packages in section 3, log out and in. If still black, log in with **Ubuntu on Xorg** and use **Screen Capture (XSHM)**. |
| The screen picker never appears | Click the `Screen` source's **Properties**, then **Select**; allow the share in the GNOME window. |
| Camera not listed in OBS | The DroidCam client is not connected, or you opened OBS before connecting it. Connect the camera, then restart OBS. Check with `ls /dev/video*`. |
| Camera permission denied | `sudo usermod -aG video $USER`, then log out and in. |
| Camera is stretched | Set the camera Resolution to 1280x720 (section 6.2) and crop in **Edit Transform** (section 6.3). |
| Nobody can hear me | Check the `Mic` source device; check the Audio Mixer meter moves; check the mic is not muted in Ubuntu **Settings, Sound, Input**. |
| Voice is quiet or hissy | Raise **Gain** by 5 dB; make sure **Noise Suppression** is on; move the mic closer. |
| Video stutters or the laptop fans scream | Lower Output (Scaled) Resolution to 1280x720; close other programs; in **Settings, Output** switch Encoder to a hardware option if your machine lists one. |
| Sound is out of sync | Right-click `Mic`, **Advanced Audio Properties**, set **Sync Offset** (try 100 ms), test again. |
| Demo shows "closed" or late submission is refused | You are on the old database. Redo section 7.1 so the seed data is dated today. |
| `ModuleNotFoundError` when starting the app | You did not activate the virtual environment: `source spm_venv/bin/activate`. |
| A notification appeared in the take | Do Not Disturb was off. Record again. |
| YouTube upload is slow or stalls | Use your phone hotspot if the WiFi is throttled; keep the tab open; do not let the laptop sleep. |
| YouTube shows "processing" for a long time | Normal for a few minutes. The link works before processing finishes, but wait for the HD version before you email it. |
| The link says "video unavailable" in a private window | Visibility is still **Private**. Change it to **Unlisted** and save. |

## 15. One-page checklist

1. OBS installed, one scene set up, ten-second test passed.
2. Do Not Disturb on, screen never blanks, charger in.
3. App running on a fresh database; Student and Lecturer windows signed in; demo practised to 20 seconds.
4. Deck open in full screen, rehearsal mode **off**; evidence windows open at the right pages.
5. Script corrected (section 13); cue card beside the screen.
6. Record. Three seconds of quiet. Speak. Three seconds of quiet. Stop.
7. Watch it fully. Convert and trim. Upload as Unlisted. Test the link in a private window. Email it before Friday 11:59 PM.
8. Put your real database back (section 7.4).
"""


def run(cmd: list[str]) -> bool:
    print("  $", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr.strip() or r.stdout.strip())
    return r.returncode == 0


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    md = OUT / "video-recording-guide.md"
    md.write_text(GUIDE.lstrip("\n"), encoding="utf-8")
    print(f"Wrote {md}")

    brand = REPO / "brand" / "brand_docx.py"
    if not (shutil.which("pandoc") and brand.exists()):
        print("\npandoc (or brand/brand_docx.py) not found. To brand it by hand, install pandoc and run:\n"
              f"  pandoc {md} -o /tmp/guide.docx\n"
              f"  python3 {brand} /tmp/guide.docx {OUT}/video-recording-guide.docx \"Video recording guide\"\n"
              f"  soffice --headless --convert-to pdf --outdir {OUT} {OUT}/video-recording-guide.docx")
        return

    docx = OUT / "video-recording-guide.docx"
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "guide.docx"
        if not run(["pandoc", str(md), "-o", str(raw)]):
            sys.exit("pandoc failed")
        if not run([sys.executable, str(brand), str(raw), str(docx), "Video recording guide"]):
            sys.exit("brand_docx.py failed")
    print(f"Wrote {docx}")

    if shutil.which("soffice"):
        if run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(OUT), str(docx)]):
            print(f"Wrote {OUT / 'video-recording-guide.pdf'}")
    else:
        print("LibreOffice (soffice) not found: open the .docx and use File > Export as PDF.")


if __name__ == "__main__":
    main()
