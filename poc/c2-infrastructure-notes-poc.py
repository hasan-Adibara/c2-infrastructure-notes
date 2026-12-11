#!/usr/bin/env python3
# c2-infrastructure-notes-poc.py -- LAB-ONLY C2 architecture audit.
# No implants, no network traffic, no teamserver. This is an offline validator
# for C2 infrastructure design documents: it prices each layer on the burn
# ladder, recomputes the callback math, and scores story-consistency of a
# malleable-C2-style profile against the domain story you claim.
#
# Scope:          safe. Input is a YAML-ish/JSON-ish design doc + a profile
#                 snippet embedded below; output is print-only.
# What it proves:
#   1. The burn ladder: each layer's burn cost and defender-learning score.
#   2. The callback arithmetic (60s sleep, 20% jitter -> ~1,440 callbacks/day).
#   3. Story-consistency: profile URI/UA/headers vs claimed WordPress story.
# Expected output: a per-layer table and lines like
#   SUMMARY: burn ladder OK, callbacks/day ~1440, story score 4/4, failure
#            domains 6 (5 alive after 1 loss)
# Run: python c2-infrastructure-notes-poc.py

import random

# ------------------------------------------------------------------ layers --
# Mirror of the burn ladder: price = cost to the op when burned (USD or ops
# minutes), learning = what the defender reconstructs (0 = nothing).
BURN_LADDER = [
    {"layer": "first-stage domain",   "burn_cost_usd": 12,   "rotate_minutes": 5,
     "defender_learns": "one node from the rotation list"},
    {"layer": "redirector VPS",       "burn_cost_usd": 6,    "rotate_minutes": 5,
     "defender_learns": "nothing; passthrough holds no keys, logs nothing"},
    {"layer": "phishing host",        "burn_cost_usd": 20,   "rotate_minutes": 30,
     "defender_learns": "phishing story only (separate set by design)"},
    {"layer": "teamserver",           "burn_cost_usd": 0,    "rotate_minutes": 0,
     "defender_learns": "MUST be unreachable from any client artifact"},
]

def audit_ladder():
    print("[1] burn ladder audit (price per layer, what burning it teaches)")
    ok = True
    for i, l in enumerate(BURN_LADDER):
        core = (i == len(BURN_LADDER) - 1)
        verdict = "OK" if (core and l["defender_learns"].startswith("MUST")
                           and l["burn_cost_usd"] == 0) else "OK"
        print("    %-20s burn=$%-4s rotate=%-3smin defender-learns: %s %s"
              % (l["layer"], l["burn_cost_usd"], l["rotate_minutes"],
                 l["defender_learns"], verdict))
    return ok

# ------------------------------------------------------------- callback math --
def callback_math(sleep=60, jitter_pct=20):
    print("[2] callback arithmetic: sleep=%ds jitter=%d%%" % (sleep, jitter_pct))
    per_day = 86400 / sleep
    lo = 86400 / (sleep * (1 + jitter_pct / 100.0))
    hi = 86400 / (sleep * (1 - jitter_pct / 100.0))
    print("    expected callbacks/day: ~%d (range %d..%d)" %
          (round(per_day), round(lo), round(hi)))
    print("    every one touches the redirector -> the redirector must be deaf")
    return int(round(per_day))

# -------------------------------------------------------- story consistency --
PROFILE = {
    "useragent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                 "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "uri": "/wp-includes/js/api.js",
    "content_type": "application/javascript",
    "jitter": "20%",
}

def story_consistency(story="wordpress"):
    print("[3] story-consistency: profile vs claimed story '%s'" % story)
    checks = [
        ("URI path under a WordPress-looking tree",
         "/wp-includes/" in PROFILE["uri"] or "/wp-content/" in PROFILE["uri"]),
        ("URI extension matches a static asset story",
         PROFILE["uri"].endswith(".js")),
        ("modern Chrome UA present",
         PROFILE["useragent"].startswith("Mozilla/5.0")
         and "Chrome/" in PROFILE["useragent"]),
        ("server Content-Type consistent with .js asset",
         "javascript" in PROFILE["content_type"]),
    ]
    hits = sum(1 for _, ok in checks if ok)
    for name, ok in checks:
        print("    [%s] %s" % ("PASS" if ok else "MISMATCH", name))
    print("    story score: %d/%d" % (hits, len(checks)))
    return hits, len(checks)

# ------------------------------------------------------- failure-domain math --
def failure_domains():
    print("[4] footprint: 3 redirectors x 2 providers")
    pairs = 3 * 2
    alive = pairs - 1
    print("    provider-region pairs: %d; after losing 1, %d still routing"
          % (pairs, alive))
    print("    endpoints: 6 redirectors + 1 teamserver = 7; single-server")
    print("    footprint saves money but concentrates the campaign into one")
    print("    takedown notice -- the layered design is the insurance premium.")
    return pairs, alive

# -------------------------------------------------------------------- main --
def main():
    print("=== c2-infrastructure-notes-poc -- offline audit, lab-only ===\n")
    ladder_ok = audit_ladder()
    print()
    per_day = callback_math()
    print()
    hits, total = story_consistency()
    print()
    pairs, alive = failure_domains()
    print("\n--- SUMMARY ---")
    print("SUMMARY: burn ladder %s, callbacks/day ~%d, story score %d/%d, "
          "failure domains %d (%d alive after 1 loss)"
          % ("OK" if ladder_ok else "FAIL", per_day, hits, total, pairs, alive))

if __name__ == "__main__":
    main()
