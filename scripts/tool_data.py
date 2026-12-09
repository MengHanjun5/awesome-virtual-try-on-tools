"""Load and validate the shared tool dataset."""

import ipaddress
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "tools.json"
CATEGORIES = {
    "clothes": "AI Clothes Try-On",
    "glasses": "Virtual Glasses Try-On",
    "jewelry": "Virtual Jewelry Try-On",
    "hair": "Virtual Hairstyle and Hair Color",
    "makeup": "Virtual Makeup",
    "all-in-one": "All-in-One Virtual Try-On",
}
PRICING = {"free": "Free", "freemium": "Freemium", "paid": "Paid", "unknown": "Unknown"}
REQUIRED = {
    "id", "name", "url", "description", "categories", "pricing",
    "requires_login", "maintainer_owned", "last_verified", "sources",
}
ID_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
DNS_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", re.IGNORECASE)
NONPUBLIC_SUFFIXES = {"localhost", "local", "localdomain", "internal", "lan", "test",
                      "invalid", "example", "onion", "alt"}


def is_public_address(address):
    ip = ipaddress.ip_address(address)
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.is_site_local:
            return False
        if ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        elif ip.sixtofour and not is_public_address(ip.sixtofour):
            return False
    return ip.is_global and not (ip.is_multicast or ip.is_reserved)


def public_url(value):
    """Check URL syntax and reject obvious nonpublic destinations without DNS."""
    if not isinstance(value, str) or not value or any(
        not 32 < ord(char) < 127 or char in "\\<>|" for char in value
    ):
        raise ValueError("expected a valid HTTP(S) URL")
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("expected an absolute HTTP(S) URL")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("URL credentials are not allowed")
    default_port = 443 if parsed.scheme == "https" else 80
    if parsed.port not in {None, default_port}:
        raise ValueError("only standard HTTP(S) ports are allowed")

    host = parsed.hostname.rstrip(".")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        labels = host.split(".")
        if (
            len(labels) < 2 or len(host) > 253 or labels[-1].isdigit()
            or labels[-1] in NONPUBLIC_SUFFIXES or host == "home.arpa"
            or host.endswith(".home.arpa")
            or not all(DNS_LABEL.fullmatch(label) for label in labels)
        ):
            raise ValueError("expected a public hostname") from None
    else:
        if not is_public_address(host):
            raise ValueError("IP address is not public")
    return parsed


def single_line(value):
    return (
        isinstance(value, str) and bool(value) and value == value.strip()
        and all(char.isprintable() for char in value)
    )


def validate_entry(tool, index, ids, urls):
    label = f"entry {index}"
    if not isinstance(tool, dict):
        return [f"{label}: expected an object"]

    errors = []
    for field in sorted(REQUIRED - tool.keys()):
        errors.append(f"{label}.{field}: required field is missing")
    identifier = tool.get("id")
    if not isinstance(identifier, str) or not ID_PATTERN.fullmatch(identifier):
        errors.append(f"{label}.id: expected a lowercase kebab-case ID")
    elif identifier in ids:
        errors.append(f"{label}.id: duplicate ID {identifier!r}")
    else:
        ids.add(identifier)
        label = f"{label} ({identifier})"

    for field in ("name", "description"):
        if not single_line(tool.get(field)):
            errors.append(f"{label}.{field}: expected nonempty, single-line text")
    description = tool.get("description")
    if isinstance(description, str) and not 20 <= len(description.split()) <= 40:
        errors.append(f"{label}.description: expected 20 to 40 words")
    if "verification_notes" in tool and not single_line(tool["verification_notes"]):
        errors.append(f"{label}.verification_notes: expected nonempty, single-line text")

    try:
        parsed = public_url(tool.get("url"))
        key = (
            parsed.hostname.rstrip(".").removeprefix("www."),
            parsed.path.rstrip("/") or "/",
            tuple(sorted(parse_qsl(parsed.query, keep_blank_values=True))),
        )
        if key in urls:
            errors.append(f"{label}.url: duplicates the URL for {urls[key]}")
        else:
            urls[key] = label
    except ValueError as error:
        errors.append(f"{label}.url: {error}")

    categories = tool.get("categories")
    if not isinstance(categories, list) or not categories:
        errors.append(f"{label}.categories: expected a nonempty array")
    elif any(not isinstance(item, str) or item not in CATEGORIES for item in categories):
        errors.append(f"{label}.categories: allowed values are {', '.join(CATEGORIES)}")
    elif len(set(categories)) != len(categories):
        errors.append(f"{label}.categories: duplicate categories")

    pricing = tool.get("pricing")
    if not isinstance(pricing, str) or pricing not in PRICING:
        errors.append(f"{label}.pricing: allowed values are {', '.join(PRICING)}")
    login = tool.get("requires_login")
    if not isinstance(login, bool) and login != "unknown":
        errors.append(f"{label}.requires_login: expected true, false, or \"unknown\"")
    if not isinstance(tool.get("maintainer_owned"), bool):
        errors.append(f"{label}.maintainer_owned: expected true or false")

    verified = tool.get("last_verified")
    if verified is not None:
        try:
            if not isinstance(verified, str) or not DATE_PATTERN.fullmatch(verified):
                raise ValueError
            date.fromisoformat(verified)
        except ValueError:
            errors.append(f"{label}.last_verified: expected a valid YYYY-MM-DD date or null")

    sources = tool.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append(f"{label}.sources: expected a nonempty array of public URLs")
    else:
        for number, source in enumerate(sources, 1):
            try:
                public_url(source)
            except ValueError as error:
                errors.append(f"{label}.sources[{number}]: {error}")
    return errors


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"{value} is not a valid JSON value")


def load_tools(path=DATA_PATH):
    """Return the validated array or raise a readable error."""
    try:
        tools = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=unique_object,
            parse_constant=reject_constant,
        )
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error
    if not isinstance(tools, list) or not tools:
        raise ValueError(f"{path}: expected a nonempty array of tools")

    ids, urls, errors = set(), {}, []
    for index, tool in enumerate(tools, 1):
        errors.extend(validate_entry(tool, index, ids, urls))
    if errors:
        raise ValueError("\n".join(errors))
    return tools
