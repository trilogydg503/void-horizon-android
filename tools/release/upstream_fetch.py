"""Bounded HTTPS fetches for host-only source preparation (never app or phone traffic).

Explicit host allowlists, no proxies/credentials/cookies, redirects only between
reviewed host pairs, size and total-time bounds. Responses are data, never executed.
"""
import hashlib
import os
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from source_bundle import ROOT, require

USER_AGENT = "VoidHorizon-source-preparation/1"


def check_url(url, hosts):
    parts = urlsplit(url)
    require(parts.scheme == "https" and parts.hostname in hosts and parts.port is None and
            not parts.username and not parts.password and not parts.query and not parts.fragment and
            all(p not in {".", ".."} for p in parts.path.split("/")), "Unreviewed upstream URL: " + url)


class _Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self, allowed):
        super().__init__()
        self.allowed = allowed

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        source, target = urlsplit(req.full_url), urlsplit(newurl)
        require(self.allowed.get(source.hostname) == target.hostname and source.path == target.path,
                "Redirect refused: " + str(source.hostname) + " -> " + str(target.hostname))
        check_url(newurl, {target.hostname})
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _open(url, hosts, redirects, accept, timeout):
    check_url(url, hosts)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _Redirects(redirects or {}))
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    return opener.open(request, timeout=timeout)


def fetch(url, limit, hosts, redirects=None, missing_ok=False, accept="*/*", deadline=120, timeout=20):
    """Whole response in memory, at most [limit] bytes. A 404 returns None only when [missing_ok]."""
    stop = time.monotonic() + deadline
    chunks, size = [], 0
    try:
        with _open(url, hosts, redirects, accept, timeout) as response:
            require(response.status == 200, "Upstream HTTP response failed: " + url)
            require(int(response.headers.get("Content-Length") or 0) <= limit, "Upstream response exceeds bound: " + url)
            while True:
                require(time.monotonic() <= stop, "Upstream total deadline exceeded: " + url)
                chunk = response.read(64 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                require(size <= limit, "Upstream response exceeds bound: " + url)
                chunks.append(chunk)
    except urllib.error.HTTPError as error:
        if missing_ok and error.code == 404:
            return None
        raise ValueError(f"Upstream HTTP {error.code}: {url}") from None
    return b"".join(chunks)


def fetch_to_file(url, path, limit, hosts, deadline, timeout=30):
    """Stream a large response to a new file under project logs; returns its SHA-256."""
    logs = (ROOT / "logs").resolve()
    require(path.resolve().is_relative_to(logs) and not path.exists(), "Large download needs a new path under logs")
    stop = time.monotonic() + deadline
    sha, size = hashlib.sha256(), 0
    fd, temporary = tempfile.mkstemp(dir=path.parent, suffix=".part")
    try:
        with os.fdopen(fd, "wb") as output, _open(url, hosts, None, "*/*", timeout) as response:
            require(response.status == 200, "Upstream HTTP response failed: " + url)
            require(int(response.headers.get("Content-Length") or 0) <= limit, "Upstream response exceeds bound: " + url)
            while True:
                require(time.monotonic() <= stop, "Upstream total deadline exceeded: " + url)
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                require(size <= limit, "Upstream response exceeds bound: " + url)
                sha.update(chunk)
                output.write(chunk)
            output.flush()
            os.fsync(output.fileno())
        os.rename(temporary, path)
    except urllib.error.HTTPError as error:
        raise ValueError(f"Upstream HTTP {error.code}: {url}") from None
    finally:
        Path(temporary).unlink(missing_ok=True)
    return sha.hexdigest()
