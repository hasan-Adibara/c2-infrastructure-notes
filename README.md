# C2 Infrastructure Notes

C2 infrastructure design is applied economics: every choice costs something, buys something, and leaks something. These notes describe how I design red team command-and-control infrastructure around those tradeoffs, so that when an indicator burns, the blast radius is one node instead of the engagement.

## Architecture principles

Separation by function comes first: payload delivery, long-haul C2, and short-haul tasking never share infrastructure. Delivery infrastructure gets clicked, scanned, and burned by design; long-haul must survive months; short-haul carries the interactive traffic that is inherently louder. When those functions share a host, the delivery burn takes the whole channel with it. Redirectors are the second principle: the operator-facing and implant-facing ends are never the same host, and the redirector layer is cheap and disposable precisely so it can be. Blast radius thinking is the third: the design question is not "will an IOC burn" but "when it burns, what else does it take down," and the correct answer is one node, which drives the one-function-per-infrastructure rule in the first place. Profile realism is the fourth and most neglected: your beacon profile should match the network it lives in. A workstation fleet that never browses at night producing HTTPS beacons at 03:00 is its own detection, and no amount of domain hygiene fixes a traffic pattern that contradicts the environment.

## Components covered

Redirector patterns range from simple port forwards to malleable fronting through third-party services, and the notes cover the tradeoffs in detection surface: simple forwards are transparent to the implant but carry the implant's fingerprint to anyone who finds them, while fronting layers absorb fingerprints but add dependencies that fail at engagement-critical moments. Domain strategy covers acquisition hygiene (age, history, passive DNS pre-checks, category and reputation status) and the honest observation that domain age helps with reputation systems but not with a SOC that has baselined its own egress. Payload staging covers what should and should not touch the long-haul: staging exposure is delivery-layer risk and belongs on delivery-layer infrastructure with separate credentials and separate failure assumptions. Operational security covers the operator side: logging what you must rather than what you want on target-facing systems, encrypted teamserver communications, and access control between operators, because the most common C2 compromise in practice is operator sloppiness, not defensive brilliance.

## Hygiene checklists

Two checklists bookend the engagement. The pre-engagement checklist covers reputation checks, certificate choices, redirector configuration review, and a dry run of the full implant-to-operator path from an environment matching the target's egress profile. The post-engagement teardown checklist is the step everyone skips and every defender eventually finds: payloads pulled, infrastructure de-categorized and repurposed or burned deliberately, DNS cleaned, logs either exported as engagement evidence or destroyed per the rules of engagement, and a written record of what existed, where, and when it was removed. I keep the teardown record because "we removed everything" is a claim, and the record is the evidence.

## What these notes are not

They are not a tool configuration guide. C2 frameworks change; the architectural constraints do not. They are also not a stealth-maximization manual: the goal is an engagement that produces clean attribution to the emulated adversary and clean lessons for the defenders, not an engagement that wins by being invisible in ways the adversary would not be.

## Scope and authorization

C2 infrastructure as described here is for authorized adversary simulation under written scope and rules of engagement, with teardown obligations and evidence handling agreed before the first implant exists. Nothing here applies to unauthorized access, and the discipline of the teardown checklist is the professional line between simulation and activity that outlives its authorization.