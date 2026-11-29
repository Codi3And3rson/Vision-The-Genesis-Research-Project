"""Exact labelled open-module matching for G-207.

Every template component must meet a named boundary slot. All slots seed the
mapping, so disconnected open components are supported without searching for
unlabelled copies elsewhere. This module makes no claim about provenance or
turnover; those are separate native-event ledger requirements.
"""
from genesis_kernel import ARITY

SCHEMA = "genesis-g207-open-template-v1"


def make_template(u, internal_ids, slots):
    ids = set(internal_ids)
    if not ids or not ids <= set(u.agents):
        raise ValueError("Template needs existing internal agents")
    named = {str(name): tuple(port) for name, port in slots.items()}
    if len(named) != len(slots) or len(set(named.values())) != len(named):
        raise ValueError("Boundary labels and ports must be distinct")
    cut = {(a, p) for a in ids for p in range(ARITY[u.agents[a]] + 1)
           if u.wires.get((a, p), (None, None))[0] not in ids}
    if set(named.values()) != cut:
        raise ValueError("Every external or free port must have exactly one slot")
    edges = [[list(a), list(b)] for a, b in u.wires.items()
             if a[0] in ids and b[0] in ids and a < b]
    template = {"schema": SCHEMA,
                "agents": [[a, u.agents[a]] for a in sorted(ids)],
                "internal_wires": sorted(edges),
                "slots": {name: list(port) for name, port in sorted(named.items())}}
    _topology(template)
    return template


def _topology(template):
    if template.get("schema") != SCHEMA:
        raise ValueError("Incompatible open template")
    species = dict(template["agents"])
    if not species or len(species) != len(template["agents"]) or any(s not in ARITY for s in species.values()):
        raise ValueError("Invalid template species or identities")
    required = {(a, p) for a, s in species.items() for p in range(ARITY[s] + 1)}
    wires = {}
    for p, q in template["internal_wires"]:
        p, q = tuple(p), tuple(q)
        if p == q or p not in required or q not in required or p in wires or q in wires:
            raise ValueError("Invalid template internal wire")
        wires[p], wires[q] = q, p
    slots = {name: tuple(port) for name, port in template["slots"].items()}
    if any(not isinstance(name, str) for name in slots) or len(set(slots.values())) != len(slots):
        raise ValueError("Invalid template slot labels")
    if set(wires) & set(slots.values()) or set(wires) | set(slots.values()) != required:
        raise ValueError("Template ports must be exactly internal wires or labelled slots")
    reached = {a for a, _ in slots.values()}
    pending = list(reached)
    for a in pending:
        for p in range(ARITY[species[a]] + 1):
            peer = wires.get((a, p))
            if peer is not None and peer[0] not in reached:
                reached.add(peer[0])
                pending.append(peer[0])
    if reached != set(species):
        raise ValueError("Every template component must meet a named boundary")
    return species, wires, slots


def match_interface(template, liveu, outside, excluded=()):
    """Return the unique slot-seeded exact bijection, or None if it fails.

    `outside` assigns each logical slot its actual outside endpoint. Every
    named endpoint must connect to the corresponding template port. Context
    agents, including all external endpoint agents, are excluded from the body.
    Additional disconnected material in the universe is not silently assigned
    to this module; resource/garbage accounting remains the caller's duty.
    """
    species, wires, slots = _topology(template)
    if set(outside) != set(slots):
        return None
    actual_outside = {name: tuple(port) for name, port in outside.items()}
    if len(set(actual_outside.values())) != len(actual_outside):
        return None
    forbidden = set(excluded) | {a for a, _ in actual_outside.values()}
    result, inverse, queue = {}, {}, []

    def assign(original, live):
        if live in forbidden or liveu.agents.get(live) != species[original]:
            return False
        if original in result:
            return result[original] == live
        if live in inverse:
            return False
        result[original], inverse[live] = live, original
        queue.append(original)
        return True

    # Seed every boundary, including components unrelated to the input root.
    for name, (original, port) in slots.items():
        peer = liveu.wires.get(actual_outside[name])
        if peer is None or peer[1] != port or not assign(original, peer[0]):
            return None
    port_slots = {port: name for name, port in slots.items()}
    for original in queue:
        live = result[original]
        for port in range(ARITY[species[original]] + 1):
            target = liveu.wires.get((live, port))
            source = wires.get((original, port))
            if source is None:
                if target != actual_outside[port_slots[original, port]]:
                    return None
            elif target is None or target[1] != source[1] or not assign(source[0], target[0]):
                return None
    return result if set(result) == set(species) else None
