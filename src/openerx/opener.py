"""Opener and referrer decisions for window.open and rel-protected links.

The module parses rel token lists and window.open feature strings, then reports
whether the opened window keeps a usable opener, whether the referrer survives,
and which risks the navigation carries.
"""

from __future__ import annotations

from collections.abc import Mapping

TRUE_VALUES = ("yes", "1", "true")
FALSE_VALUES = ("no", "0", "false")

SAME_ORIGIN = "same-origin"


def parse_rel(value):
    """Return the folded, de-duplicated rel tokens in lexicographic order.

    ``rel`` is a whitespace-separated token list; a comma is *not* a
    separator.  Tokens are lowercased and de-duplicated before being sorted.
    """
    if value is None:
        return ()
    if not isinstance(value, str):
        raise ValueError("invalid rel")
    seen = set()
    tokens = []
    for token in value.split():
        token = token.lower()
        if token not in seen:
            seen.add(token)
            tokens.append(token)
    return tuple(sorted(tokens))


def parse_features(value):
    """Return the parsed window.open feature map.

    Features are comma-separated ``name`` or ``name=value`` pairs.  Names are
    lowercased.  A bare name is true.  ``yes``/``1``/``true`` are true and
    ``no``/``0``/``false`` are false, case-insensitively.  Any other
    all-digit value becomes an integer, and anything else is kept verbatim.
    Unknown features are tolerated rather than rejected.
    """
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
        key = name.strip().lower()
        if not key:
            continue
        if not sep:
            features[key] = True
            continue
        token = raw.strip()
        folded = token.lower()
        if folded in TRUE_VALUES:
            features[key] = True
        elif folded in FALSE_VALUES:
            features[key] = False
        elif token.isdigit():
            features[key] = int(token)
        else:
            features[key] = token
    return features


def _flag(features, name):
    return features.get(name) is True


def _fold_target(target):
    if not isinstance(target, str):
        return ""
    return target.strip().lower()


def opener_decision(link):
    """Return opener and referrer state plus risk codes for one navigation.

    The opener is severed when ``rel`` carries ``noopener`` or ``noreferrer``,
    when a feature of the same name is true, or when the opening strategy is
    ``same-origin``.  ``noreferrer`` additionally suppresses the referrer.
    """
    if not isinstance(link, Mapping):
        raise ValueError("invalid link")
    rel = parse_rel(link.get("rel"))
    features = parse_features(link.get("features"))
    target = _fold_target(link.get("target"))
    coop = link.get("coop")
    coop = coop.strip().lower() if isinstance(coop, str) else ""
    same_origin = coop == SAME_ORIGIN

    rel_tokens = set(rel)
    rel_noopener = "noopener" in rel_tokens
    rel_noreferrer = "noreferrer" in rel_tokens
    feature_noopener = _flag(features, "noopener")
    feature_noreferrer = _flag(features, "noreferrer")

    noreferrer = rel_noreferrer or feature_noreferrer
    severs_opener = (
        rel_noopener
        or rel_noreferrer
        or feature_noopener
        or feature_noreferrer
        or same_origin
    )
    opener = not severs_opener
    referrer = not noreferrer

    blank = target == "_blank"
    codes = set()
    if blank and opener:
        codes.add("blank-opener-risk")
    if blank and referrer:
        codes.add("referrer-leak")
    if same_origin:
        codes.add("coop-severs-opener")
    return {"opener": opener, "referrer": referrer, "codes": sorted(codes)}
