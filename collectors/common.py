"""Request and archive public status pages under a shared collection policy."""

import time
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser


ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "IncidentMatchCollector/0.1"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class StatusSite:
    def __init__(self, origin, delay):
        self.origin = origin
        self.delay = delay
        self.next_request = 0.0
        self.opener = build_opener(NoRedirect())
        self.rules = RobotFileParser(self.origin + "/robots.txt")
        raw = self.request("/robots.txt", "text/plain").decode("utf-8-sig")
        directives = [line.partition("#")[0].strip() for line in raw.splitlines()]
        rules = [
            line.partition(":")[2]
            for line in directives
            if line.lower().startswith(("allow:", "disallow:"))
        ]
        if not any(line.lower().startswith("user-agent:") for line in directives):
            raise ValueError("Unrecognized robots.txt response")
        if any("*" in rule or "$" in rule for rule in rules):
            raise ValueError("robots.txt uses patterns this parser cannot safely evaluate")
        self.rules.parse(directives)
        self.delay = max(delay, self.rules.crawl_delay(USER_AGENT) or 0)
        request_rate = self.rules.request_rate(USER_AGENT)
        if request_rate and request_rate.requests:
            self.delay = max(self.delay, request_rate.seconds / request_rate.requests)
        self.next_request = max(self.next_request, time.monotonic() + self.delay)

    def request(self, path, content_type):
        time.sleep(max(0, self.next_request - time.monotonic()))
        request = Request(self.origin + path, headers={"User-Agent": USER_AGENT})
        try:
            with self.opener.open(request, timeout=30) as response:
                if response.headers.get_content_type() != content_type:
                    raise ValueError(f"Unexpected content type for {path}")
                return response.read()
        finally:
            self.next_request = time.monotonic() + self.delay

    def page(self, path, content_type="text/html"):
        if not self.rules.can_fetch(USER_AGENT, self.origin + path):
            raise ValueError(f"robots.txt disallows {path}")
        return self.request(path, content_type)


def save_raw(target, body):
    handle = NamedTemporaryFile(dir=target.parent, suffix=".part", delete=False)
    temporary = Path(handle.name)
    try:
        with handle:
            handle.write(body)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
