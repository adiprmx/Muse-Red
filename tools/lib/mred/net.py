"""HTTP + raw socket primitives with TLS bypass, proxy, jitter and parallel map.

Stdlib only. For operations that need a real browser fingerprint, call
`curl_cffi` through `cffi_get()` - it is used only when installed.
"""
import json
import random
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0",
    "Mozilla/5.0 (Linux; Android 16; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
]

PROXY = None      # "http://user:pass@host:port"
JITTER = (0.15, 0.6)


def set_proxy(url):
    global PROXY
    PROXY = url


def ua():
    return random.choice(UAS)


class Resp:
    __slots__ = ("status", "headers", "body", "url", "elapsed", "error")

    def __init__(self, status, headers, body, url, elapsed, error=None):
        self.status, self.body, self.url = status, body, url
        self.elapsed, self.error = elapsed, error
        self.headers = {str(k).lower(): str(v) for k, v in (headers or {}).items()}

    @property
    def text(self):
        return self.body.decode("utf-8", "ignore")

    @property
    def length(self):
        return len(self.body)

    def h(self, name, default=""):
        return self.headers.get(name.lower(), default)

    def json(self):
        try:
            return json.loads(self.text)
        except Exception:
            return None

    def __repr__(self):
        return f"<{self.status} {self.length}b {self.elapsed * 1000:.0f}ms>"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        return None


def request(url, method="GET", headers=None, data=None, timeout=15, follow=True,
            insecure=True, proxy=None, jitter=False):
    hdrs = {"User-Agent": ua(), "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9", "Connection": "close"}
    if headers:
        hdrs.update(headers)
    body = None
    if data is not None:
        if isinstance(data, dict):
            body = urllib.parse.urlencode(data).encode()
            hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
        elif isinstance(data, str):
            body = data.encode()
        else:
            body = data
    ctx = ssl.create_default_context()
    if insecure:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    handlers = [urllib.request.HTTPSHandler(context=ctx)]
    if not follow:
        handlers.append(_NoRedirect())
    px = proxy or PROXY
    if px:
        handlers.append(urllib.request.ProxyHandler({"http": px, "https": px}))
    opener = urllib.request.build_opener(*handlers)
    req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    if jitter:
        time.sleep(random.uniform(*JITTER))
    t0 = time.time()
    try:
        r = opener.open(req, timeout=timeout)
        return Resp(r.status, dict(r.headers), r.read(), r.geturl(), time.time() - t0)
    except urllib.error.HTTPError as e:
        return Resp(e.code, dict(e.headers or {}), e.read(), url, time.time() - t0)
    except Exception as e:
        return Resp(None, {}, b"", url, time.time() - t0, f"{type(e).__name__}: {e}")


def get(url, **kw):
    return request(url, "GET", **kw)


def post(url, data=None, **kw):
    return request(url, "POST", data=data, **kw)


def pmap(fn, items, workers=10):
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(fn, items))


def tcp(host, port, timeout=2.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def banner(host, port, timeout=2.5, probe=b"\r\n"):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.settimeout(timeout)
        if probe:
            s.sendall(probe)
        data = s.recv(2048)
        s.close()
        return data.decode("utf-8", "ignore").strip().replace("\r\n", " | ")[:200]
    except Exception:
        return ""


def raw_http(host, port, payload, tls=False, timeout=6, read_all=True):
    """Send a byte payload verbatim, return everything the server says.
    Used by request smuggling, header injection and custom protocol probes."""
    s = socket.create_connection((host, port), timeout=timeout)
    if tls:
        ctx = ssl.create_default_context()
        ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
        s = ctx.wrap_socket(s, server_hostname=host)
    s.settimeout(timeout)
    s.sendall(payload if isinstance(payload, bytes) else payload.encode())
    if not read_all:
        return s
    buf = b""
    try:
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            buf += chunk
    except socket.timeout:
        pass
    finally:
        s.close()
    return buf


def cffi_get(url, impersonate="chrome131", **kw):
    """Real browser TLS fingerprint, when curl_cffi is installed."""
    try:
        from curl_cffi import requests as creq
    except ImportError:
        return None
    try:
        r = creq.get(url, impersonate=impersonate, timeout=kw.get("timeout", 20),
                     proxies={"https": PROXY, "http": PROXY} if PROXY else None)
        return Resp(r.status_code, dict(r.headers), r.content, url, 0)
    except Exception as e:
        return Resp(None, {}, b"", url, 0, str(e))


def signature(r):
    return (r.status, r.length, len(r.text.split()))
