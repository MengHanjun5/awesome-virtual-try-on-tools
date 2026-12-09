#!/usr/bin/env python3
"""Check public tool links and report their HTTP status."""

import argparse
import http.client
import ipaddress
import math
import socket
import ssl
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin, urlunsplit

from tool_data import DATA_PATH, is_public_address, load_tools, public_url


REDIRECTS = {301, 302, 303, 307, 308}
RESTRICTED = {401, 403, 407, 429, 451}
BROKEN = {404, 410}
TRANSIENT = {408, 425, 500, 502, 503, 504}
MAX_REDIRECTS = 5
REQUEST_INTERVAL = 1.0
USER_AGENT = "AwesomeVirtualTryOnTools-LinkChecker/1.0"


class RestrictedTarget(ValueError):
    """An HTTP destination outside the checker policy."""


class PublicConnection(http.client.HTTPConnection):
    """Connect to a vetted IP while preserving HTTP Host and TLS verification."""

    def __init__(self, parsed, timeout, tls_context):
        host = parsed.hostname.rstrip(".")
        port = 443 if parsed.scheme == "https" else 80
        self.default_port = port
        super().__init__(host, port=port, timeout=timeout)
        self.tls_context = tls_context if parsed.scheme == "https" else None

    def connect(self):
        try:
            ipaddress.ip_address(self.host)
            lookup_host = self.host
        except ValueError:
            lookup_host = self.host + "."
        records = socket.getaddrinfo(lookup_host, self.port, type=socket.SOCK_STREAM)
        addresses = list(dict.fromkeys(record[4][0] for record in records))
        if not addresses:
            raise OSError("DNS returned no addresses")
        if any(not is_public_address(address) for address in addresses):
            raise RestrictedTarget("DNS returned a nonpublic address")

        deadline = time.monotonic() + self.timeout
        for address in addresses:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("connection timed out")
            try:
                self.sock = socket.create_connection((address, self.port), timeout=remaining)
                break
            except OSError:
                if address == addresses[-1]:
                    raise
        if self.tls_context:
            self.sock = self.tls_context.wrap_socket(self.sock, server_hostname=self.host)


class LinkChecker:
    def __init__(self, timeout, retries):
        self.timeout = timeout
        self.retries = retries
        self.tls_context = ssl.create_default_context()
        self.next_request = 0.0

    def request(self, parsed):
        target = urlunsplit(("", "", parsed.path or "/", parsed.query, ""))
        for attempt in range(self.retries + 1):
            delay = self.next_request - time.monotonic()
            if delay > 0:
                time.sleep(delay)

            connection = PublicConnection(parsed, self.timeout, self.tls_context)
            try:
                connection.request("GET", target, headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "text/html,application/xhtml+xml,*/*;q=0.1",
                    "Connection": "close",
                })
                with connection.getresponse() as response:
                    status = response.status
                    location = response.getheader("Location")
                    retry_after = response.getheader("Retry-After")
                if status not in TRANSIENT or retry_after or attempt == self.retries:
                    return status, location
            except ssl.SSLCertVerificationError:
                raise
            except (OSError, http.client.HTTPException):
                if attempt == self.retries:
                    raise
            finally:
                connection.close()
                self.next_request = time.monotonic() + REQUEST_INTERVAL

    def check(self, url):
        current = url
        hops = []
        visited = set()
        for _ in range(MAX_REDIRECTS + 1):
            try:
                parsed = public_url(current)
                target = parsed._replace(fragment="").geturl()
                if target in visited:
                    return "Redirect error", "redirect loop", hops
                visited.add(target)
                status, location = self.request(parsed)
            except ValueError as error:
                return "Restricted", str(error), hops
            except (OSError, http.client.HTTPException) as error:
                return "Network error", str(error), hops

            if status in REDIRECTS:
                if not location:
                    return "Redirect error", f"HTTP {status} without Location", hops
                if len(hops) == MAX_REDIRECTS:
                    return "Redirect error", f"more than {MAX_REDIRECTS} redirects", hops
                try:
                    current = urljoin(target, location)
                except ValueError as error:
                    return "Redirect error", f"invalid Location: {error}", hops
                hops.append(target)
                continue

            detail = f"HTTP {status} at {target}"
            if 200 <= status < 300:
                return ("Redirected" if hops else "OK"), detail, hops
            if status in RESTRICTED:
                return "Restricted", detail, hops
            if status in BROKEN:
                return "Broken", detail, hops
            if status in {408, 425} or status >= 500:
                return "Temporary HTTP error", detail, hops
            return "HTTP error", detail, hops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_PATH, help="path to the tool dataset")
    parser.add_argument("--timeout", type=float, default=10.0, help="socket timeout in seconds")
    parser.add_argument("--retries", type=int, choices=range(3), default=1,
                        help="additional attempts for transient errors")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a positive, finite number")

    try:
        tools = load_tools(args.data)
    except ValueError as error:
        print(f"Could not load tools:\n{error}", file=sys.stderr)
        return 2

    checker = LinkChecker(args.timeout, args.retries)
    totals = Counter()
    print(f"Checking {len(tools)} public tool URLs.", flush=True)
    for tool in sorted(tools, key=lambda tool: tool["name"].casefold()):
        result, detail, hops = checker.check(tool["url"])
        totals[result] += 1
        redirects = f" after {len(hops)} redirect(s)" if hops else ""
        print(f"[{result}] {tool['name']}{redirects} — {detail}", flush=True)

    print("Summary — " + ", ".join(f"{name}: {count}" for name, count in sorted(totals.items())))
    if totals["Broken"]:
        print("Review broken links in a browser before changing the dataset.")
    return int(totals["Broken"] > 0)


if __name__ == "__main__":
    sys.exit(main())
