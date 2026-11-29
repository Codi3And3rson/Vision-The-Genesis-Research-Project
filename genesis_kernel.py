"""GENESIS Seed 0.1 — deterministic interaction-combinator world kernel.

Only three computational agents (gamma, delta, epsilon), with the canonical six
interaction rules. Port-graph topology is mutable; history is persistent.

This is a mathematical substrate, not a simulation of emergent life or an LLM.
See README.md for exact semantics, limitations, and instructions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ARITY = {"gamma": 2, "delta": 2, "epsilon": 0}
Port = tuple[int, int]


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


@dataclass
class Universe:
    """Port graph under Lafont's interaction combinators, with host-side budgets."""

    capacity: int = 256
    fuel: int = 1000
    agents: dict[int, str] = field(default_factory=dict)
    wires: dict[Port, Port] = field(default_factory=dict)
    next_id: int = 1
    tick: int = 0

    def new_agent(self, symbol: str) -> int:
        if symbol not in ARITY:
            raise ValueError(f"Unknown symbol: {symbol}")
        if len(self.agents) >= self.capacity:
            raise RuntimeError("Insufficient substrate capacity")
        node_id = self.next_id
        self.next_id += 1
        self.agents[node_id] = symbol
        return node_id

    def _valid_port(self, p: Port) -> bool:
        n, i = p
        return n in self.agents and 0 <= i <= ARITY[self.agents[n]]

    def connect(self, a: Port, b: Port) -> None:
        if not self._valid_port(a) or not self._valid_port(b):
            raise ValueError("Connection references an invalid port")
        if a == b:
            raise ValueError("A port cannot connect to itself")
        if a in self.wires or b in self.wires:
            raise ValueError("Port is already connected")
        self.wires[a] = b
        self.wires[b] = a

    def validate(self) -> None:
        if self.fuel < 0 or self.capacity < 0 or len(self.agents) > self.capacity:
            raise AssertionError("Resource budget invalid")
        if self.next_id <= max(self.agents, default=0):
            raise AssertionError("Next identifier is not monotonic")
        if self.tick < 0:
            raise AssertionError("Negative tick")
        for a, b in self.wires.items():
            if not self._valid_port(a) or not self._valid_port(b):
                raise AssertionError("Dangling or invalid wire endpoint")
            if a == b or self.wires.get(b) != a:
                raise AssertionError("Wire symmetry invariant violated")

    def active_pairs(self) -> list[tuple[int, int]]:
        result = []
        for a in sorted(self.agents):
            b = self.wires.get((a, 0))
            if b is not None and b[1] == 0 and a < b[0]:
                result.append((a, b[0]))
        return result

    def state(self) -> dict[str, Any]:
        edges = []
        for a, b in self.wires.items():
            if a < b:
                edges.append([list(a), list(b)])
        return {
            "format": "genesis-ic-0.1",
            "capacity": self.capacity,
            "fuel": self.fuel,
            "tick": self.tick,
            "next_id": self.next_id,
            "agents": [[n, symbol] for n, symbol in sorted(self.agents.items())],
            "wires": sorted(edges),
        }

    @classmethod
    def from_state(cls, state: dict[str, Any]) -> Universe:
        if state.get("format") != "genesis-ic-0.1":
            raise ValueError("Incompatible universe format")
        u = cls(capacity=state["capacity"], fuel=state["fuel"])
        u.agents = {int(n): s for n, s in state["agents"]}
        u.next_id = int(state["next_id"])
        u.tick = int(state["tick"])
        for a, b in state["wires"]:
            u.connect(tuple(a), tuple(b))
        u.validate()
        return u

    def rewrite(self, a: int, b: int) -> str:
        """Apply exactly one local interaction rule, preserving all external wires.

        Uses boundary-equivalence gluing. This correctly handles even loops
        between auxiliary ports of the consumed pair.
        """
        if a == b or a not in self.agents or b not in self.agents:
            raise ValueError("Active pair references missing/distinct agents")
        if self.wires.get((a, 0)) != (b, 0):
            raise ValueError("Agents do not meet on principal ports")
        if self.fuel <= 0:
            raise RuntimeError("No computation fuel remains")

        sa, sb = self.agents[a], self.agents[b]
        if {sa, sb} == {"gamma", "delta"} and len(self.agents) + 2 > self.capacity:
            raise RuntimeError("Commutation requires two additional substrate slots")

        # Normalize unlike arity-2 pair; erasure requires no normalization.
        if sa == "delta" and sb == "gamma":
            a, b = b, a
            sa, sb = sb, sa
        if sa == "epsilon" and sb != "epsilon":
            a, b = b, a
            sa, sb = sb, sa

        boundaries = [(node, p) for node, typ in ((a, sa), (b, sb)) for p in range(1, ARITY[typ] + 1)]
        boundary_set = set(boundaries)
        # Union-find of a tiny local patch. Port endpoints are immutable labels.
        parent: dict[Port, Port] = {}

        def root(x: Port) -> Port:
            if x not in parent:
                parent[x] = x
            if parent[x] != x:
                parent[x] = root(parent[x])
            return parent[x]

        def fuse(x: Port, y: Port) -> None:
            rx, ry = root(x), root(y)
            if rx != ry:
                parent[ry] = rx

        # Remember how the pair's auxiliary ports were attached to the old net.
        for p in boundaries:
            root(p)
            other = self.wires.get(p)
            if other is not None:
                fuse(p, other)

        # Detach all wires touching either consumed node, then delete the pair.
        consumed = {a, b}
        for p in list(self.wires):
            if p[0] in consumed and p in self.wires:
                other = self.wires.pop(p)
                self.wires.pop(other, None)
        del self.agents[a]
        del self.agents[b]

        rule = ""
        if sa == sb:
            rule = f"{sa}-{sb}"
            if sa == "gamma":
                # Constructor annihilation is crossed.
                fuse((a, 1), (b, 2))
                fuse((a, 2), (b, 1))
            elif sa == "delta":
                # Duplicator annihilation is parallel.
                fuse((a, 1), (b, 1))
                fuse((a, 2), (b, 2))
            # epsilon-epsilon leaves no external ports.
        elif sb == "epsilon":
            rule = f"{sa}-epsilon"
            for original in ((a, 1), (a, 2)):
                e = self.new_agent("epsilon")
                fuse(original, (e, 0))
        else:
            # gamma-delta: exact four-agent commutation topology.
            rule = "gamma-delta"
            p, q = self.new_agent("delta"), self.new_agent("delta")
            r, s = self.new_agent("gamma"), self.new_agent("gamma")
            for ext, new_port in [
                ((a, 1), (p, 0)), ((a, 2), (q, 0)),
                ((b, 1), (r, 0)), ((b, 2), (s, 0)),
            ]:
                fuse(ext, new_port)
            for x, y in [
                ((p, 1), (r, 1)), ((p, 2), (s, 1)),
                ((q, 1), (r, 2)), ((q, 2), (s, 2)),
            ]:
                fuse(x, y)

        # All non-boundary endpoints in a component should occur in pairs;
        # a singleton remains a free port. This also handles feedback loops.
        components: dict[Port, set[Port]] = defaultdict(set)
        for item in list(parent):
            if item not in boundary_set and item[0] in self.agents:
                components[root(item)].add(item)
        for endpoints in components.values():
            if len(endpoints) == 2:
                x, y = sorted(endpoints)
                self.connect(x, y)
            elif len(endpoints) > 2:
                raise AssertionError("Invalid interaction topology: nonlinear port")

        self.tick += 1
        self.fuel -= 1
        self.validate()
        return rule

    def step(self) -> dict[str, Any] | None:
        pairs = self.active_pairs()
        if not pairs:
            return None
        a, b = pairs[0]
        rule = self.rewrite(a, b)
        return {"action": "rewrite", "pair": [a, b], "rule": rule}


def make_seed(kind: str = "erase-chain", *, capacity: int = 256, fuel: int = 1000) -> Universe:
    u = Universe(capacity=capacity, fuel=fuel)
    a = u.new_agent("gamma")
    b = u.new_agent("delta")
    u.connect((a, 0), (b, 0))
    if kind == "erase-chain":
        # Starter configuration contains interactions, not life or reproduction.
        for p in ((a, 1), (a, 2), (b, 1), (b, 2)):
            e = u.new_agent("epsilon")
            u.connect(p, (e, 0))
    elif kind != "bare-pair":
        raise ValueError(f"Unknown seed type: {kind}")
    u.validate()
    return u


class UniverseArchive:
    """Transactional SQLite state plus hash-linked, replayable event history."""

    def __init__(self, path: str | Path):
        self.path = str(path)
        self.db = sqlite3.connect(self.path)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS worlds (
                name TEXT PRIMARY KEY, state_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                name TEXT NOT NULL,
                seq INTEGER NOT NULL,
                payload_json TEXT NOT NULL,
                state_hash TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                event_hash TEXT NOT NULL,
                PRIMARY KEY (name, seq),
                FOREIGN KEY (name) REFERENCES worlds(name)
            );
        """)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    @staticmethod
    def event_hash(previous: str, state_hash: str, payload: dict[str, Any]) -> str:
        return digest({"previous": previous, "state_hash": state_hash, "payload": payload})

    def initialize(self, name: str, world: Universe) -> None:
        snapshot = world.state()
        payload = {"action": "initialize", "state": snapshot}
        h = digest(snapshot)
        eh = self.event_hash("GENESIS", h, payload)
        with self.db:
            self.db.execute("INSERT INTO worlds VALUES (?, ?)", (name, canonical(snapshot)))
            self.db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)",
                            (name, 0, canonical(payload), h, "GENESIS", eh))

    def load(self, name: str) -> Universe:
        row = self.db.execute("SELECT state_json FROM worlds WHERE name=?", (name,)).fetchone()
        if not row:
            raise KeyError(f"Universe '{name}' not found")
        return Universe.from_state(json.loads(row[0]))

    def commit_step(self, name: str, world: Universe, action: dict[str, Any]) -> None:
        with self.db:
            latest = self.db.execute(
                "SELECT seq, event_hash FROM events WHERE name=? ORDER BY seq DESC LIMIT 1", (name,)
            ).fetchone()
            if latest is None:
                raise KeyError(name)
            seq, previous_hash = latest
            old = self.db.execute("SELECT state_json FROM worlds WHERE name=?", (name,)).fetchone()
            if old is None:
                raise RuntimeError("World disappeared from archive")
            previous_world = Universe.from_state(json.loads(old[0]))
            if previous_world.tick != world.tick - 1:
                raise RuntimeError("Stale world: reload current archive state before committing")
            # Do not trust a caller's claim that a state transition was lawful.
            if action.get("action") != "rewrite" or not isinstance(action.get("pair"), list):
                raise ValueError("Only documented local rewrites can be committed")
            if previous_world.rewrite(*action["pair"]) != action.get("rule"):
                raise ValueError("Claimed rewrite rule does not match the laws")
            snapshot = world.state()
            if previous_world.state() != snapshot:
                raise ValueError("Submitted state violates the universe's transition laws")
            state_hash = digest(snapshot)
            event_hash = self.event_hash(previous_hash, state_hash, action)
            self.db.execute("UPDATE worlds SET state_json=? WHERE name=?",
                            (canonical(snapshot), name))
            self.db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)",
                            (name, seq + 1, canonical(action), state_hash, previous_hash, event_hash))

    def verify(self, name: str) -> dict[str, Any]:
        rows = self.db.execute(
            "SELECT seq,payload_json,state_hash,previous_hash,event_hash "
            "FROM events WHERE name=? ORDER BY seq", (name,)
        ).fetchall()
        if not rows:
            raise KeyError(name)
        previous = "GENESIS"
        reconstructed = None
        for i, (seq, payload_json, state_hash, prior, event_hash) in enumerate(rows):
            if seq != i or previous != prior:
                raise AssertionError(f"Broken event chain at {seq}")
            payload = json.loads(payload_json)
            if self.event_hash(prior, state_hash, payload) != event_hash:
                raise AssertionError(f"Event hash mismatch at {seq}")
            if i == 0:
                if payload.get("action") != "initialize":
                    raise AssertionError("Missing initialization")
                reconstructed = Universe.from_state(payload["state"])
            else:
                if payload.get("action") != "rewrite":
                    raise AssertionError(f"Unexpected action at {seq}")
                a, b = payload["pair"]
                if reconstructed.rewrite(a, b) != payload["rule"]:
                    raise AssertionError(f"Rule mismatch at {seq}")
            if digest(reconstructed.state()) != state_hash:
                raise AssertionError(f"Replay mismatch at event {seq}")
            previous = event_hash
        if self.load(name).state() != reconstructed.state():
            raise AssertionError("Current snapshot differs from replayed history")
        return {"events": len(rows), "ticks": reconstructed.tick,
                "agents": len(reconstructed.agents), "verified": True,
                "final_state_hash": digest(reconstructed.state())}


def main() -> None:
    parser = argparse.ArgumentParser(description="GENESIS mathematical seed")
    parser.add_argument("command", choices=("init", "step", "status", "verify", "demo"))
    parser.add_argument("--db", default="genesis.sqlite", help="SQLite world archive")
    parser.add_argument("--world", default="first-universe")
    parser.add_argument("--seed", default="erase-chain", choices=("erase-chain", "bare-pair"))
    parser.add_argument("--capacity", type=int, default=256)
    parser.add_argument("--fuel", type=int, default=1000)
    parser.add_argument("--count", type=int, default=20)
    args = parser.parse_args()
    with UniverseArchive(args.db) as archive:
        if args.command in ("init", "demo"):
            archive.initialize(args.world, make_seed(args.seed, capacity=args.capacity, fuel=args.fuel))
        if args.command in ("step", "demo"):
            world = archive.load(args.world)
            for _ in range(args.count):
                if world.fuel <= 0:
                    print("FUEL_EXHAUSTED")
                    break
                event = world.step()
                if event is None:
                    print("NORMAL_FORM_REACHED")
                    break
                archive.commit_step(args.world, world, event)
                print(f"tick={world.tick} rule={event['rule']} agents={len(world.agents)} fuel={world.fuel}")
        if args.command in ("init", "step", "status", "demo"):
            u = archive.load(args.world)
            print(canonical({"world": args.world, "tick": u.tick, "agents": len(u.agents),
                             "active_pairs": u.active_pairs(), "fuel": u.fuel,
                             "capacity": u.capacity, "state_hash": digest(u.state())}))
        if args.command in ("verify", "demo"):
            print("VERIFY", canonical(archive.verify(args.world)))


if __name__ == "__main__":
    main()
