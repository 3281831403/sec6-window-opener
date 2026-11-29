"""Opener and referrer decisions for window.open and rel-protected links.

The module parses rel token lists and window.open feature strings, then reports
whether the opened window keeps a usable opener, whether the referrer survives,
and which risks the navigation carries.
"""

from __future__ import annotations

from collections.abc import Mapping

TRUE_VALUES = ("yes", "1", "true")
FALSE_VALUES = ("no", "0", "false")


def parse_rel(value):
    """Return the folded, de-duplicated rel tokens in lexicographic order."""
    if value is None:
        return ()
    if not isinstance(value, str):
        raise ValueError("invalid rel")
    tokens = []
    for token in value.split(","):
        token = token.strip()
        if token and token not in tokens:
            tokens.append(token)
    return tuple(sorted(tokens))


def parse_features(value):
    """Return the parsed window.open feature map."""
    if value is None:
        return {}
    if not isinstance(value, str):
        raise ValueError("invalid features")
    features = {}
    for item in value.split(","):
        item = item.strip()
        if not item:
            continue
        name, sep, raw = item.partition("=")
        key = name.strip()
        if not key:
            continue
        if not sep:
            continue
        token = raw.strip().lower()
        if token == "yes":
            features[key] = True
        elif token in FALSE_VALUES:
            features[key] = False
        elif token.isdigit():
            features[key] = int(token)
        else:
            raise ValueError("invalid feature")
    return features


def _flag(features, name):
    return features.get(name) is True


def opener_decision(link):
    """Return opener and referrer state plus risk codes for one navigation."""
    if not isinstance(link, Mapping):
        raise ValueError("invalid link")
    rel = parse_rel(link.get("rel"))
    features = parse_features(link.get("features"))
    target = link.get("target") or ""
    noopener = "noopener" in rel or _flag(features, "noopener")
    noreferrer = "noreferrer" in rel or _flag(features, "noreferrer")
    opener = not noopener
    referrer = True
    codes = []
    blank = target == "_blank"
    if blank and opener:
        codes.append("blank-opener-risk")
    if blank and referrer:
        codes.append("referrer-leak")
    return {"opener": opener, "referrer": referrer, "codes": sorted(set(codes))}