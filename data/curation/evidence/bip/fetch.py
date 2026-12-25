"""Polite cached fetcher for public BIP pages (>=0.7 s spacing, retries, on-disk cache, stop on block)."""
import hashlib, json, sys, time, threading
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache" / "raw"
CACHE.mkdir(parents=True, exist_ok=True)
UA = "street-names-research/1.0"
HOSTS = {"www.bip.krakow.pl", "bip.krakow.pl", "edziennik.malopolska.uw.gov.pl"}
GAP = 0.8
_last = [0.0]
class Blocked(RuntimeError): pass
def cpath(url): return CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".bin")
def fetch(url, retries=3):
    p = cpath(url)
    if p.exists() and p.stat().st_size: return p.read_bytes()
    if urlsplit(url).hostname not in HOSTS: raise ValueError("host not allowed: " + url)
    err = None
    for i in range(retries):
        time.sleep(max(0, _last[0] + GAP - time.time()))
        try:
            with urlopen(Request(url, headers={"User-Agent": UA}), timeout=40) as r: b = r.read()
            _last[0] = time.time()
            if b[:20000].lower().find(b"g-recaptcha") >= 0 and len(b) < 8000: raise Blocked(url)
            p.write_bytes(b)
            with open(ROOT / "cache" / "index.jsonl", "a", encoding="utf8") as f:
                f.write(json.dumps({"url": url, "file": p.name, "bytes": len(b), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")
            return b
        except HTTPError as e:
            _last[0] = time.time(); err = e
            if e.code in (403, 429): raise Blocked(f"{e.code} {url}")
            if e.code == 404: raise
        except Blocked: raise
        except Exception as e:
            _last[0] = time.time(); err = e
        time.sleep(3 * (i + 1))
    raise err
def text(url):
    b = fetch(url)
    try: return b.decode("utf8")
    except UnicodeDecodeError: return b.decode("iso-8859-2", "replace")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); print(text(sys.argv[1]))
