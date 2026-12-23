#!/usr/bin/env python3
"""Compare the web CV with the PDF CV word by word. Exit 1 when they differ.

Usage: scripts/check_cv.py [url or HTML file]   (default: the served page)
Needs pdftotext.
"""
import collections, html, pathlib, re, subprocess, sys, time, urllib.request

PDF = pathlib.Path(__file__).resolve().parent.parent / "cv/Hyunsoo_Cha_Resume_CV.pdf"
source = sys.argv[1] if len(sys.argv) > 1 else f"https://hyunsoocha.github.io/cv/?t={int(time.time())}"
if source.startswith("http"):
    page = urllib.request.urlopen(source, timeout=20).read().decode()
else:
    page = pathlib.Path(source).read_text()


def squash(text):
    return re.sub(r"\W", "", text).lower()


def words(text):
    return collections.Counter(re.findall(r"\w+", text.lower()))


# Only the CV itself: no navigation, download link or section headings
body = page[page.index("<aside"):page.index("</main>")]
headings = {squash(html.unescape(h)) for h in re.findall(r"<h2>(.*?)</h2>", body)}
body = re.sub(r"<h2>.*?</h2>|<a [^>]*download[^>]*>.*?</a>", " ", body)
web = words(html.unescape(re.sub(r"<[^>]+>", " ", body)))

lines = subprocess.run(["pdftotext", "-layout", PDF, "-"], capture_output=True, text=True, check=True).stdout.splitlines()
pdf = words("\n".join(l for l in lines if squash(l) not in headings and "curriculumvitae" not in squash(l)))

for name, extra in (("Only in the PDF", pdf - web), ("Only on the web", web - pdf)):
    if extra:
        print(f"{name}: {dict(extra)}")
if pdf != web:
    sys.exit(1)
print(f"Web CV and PDF match ({sum(pdf.values())} words)")
