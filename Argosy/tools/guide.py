"""docs/guide.html -> docs/ARGOSY-GUIDE.pdf, with the version from build.py (prints with Edge or Chrome)"""
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
version = re.search(r'^VERSION = "(.*?)"', (ROOT/"build.py").read_text(), re.M)[1]
browser = next(p for p in map(Path, (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                                     r"C:\Program Files\Google\Chrome\Application\chrome.exe")) if p.exists())
page = ROOT/"docs/_guide.html"
page.write_text((ROOT/"docs/guide.html").read_text(encoding="utf-8").replace("@VERSION@", version), encoding="utf-8")
out = ROOT/"docs/ARGOSY-GUIDE.pdf"
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
    subprocess.run([str(browser), "--headless", "--disable-gpu", f"--user-data-dir={profile}", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", page.as_uri()], check=True, capture_output=True, timeout=90)
page.unlink()
print(out, out.stat().st_size, "bytes")
