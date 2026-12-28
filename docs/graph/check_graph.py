#!/usr/bin/env python3
"""Is there a next step for every result? Reads graph.json and says what is missing: a result without an edge, a step nobody reaches, a step with no
way to an end, a circle without a limit. Circles are found in the ways themselves; no mark is needed. Exit 0: sound, 1: not, 2: could not read it. usage: check_graph.py [FILE]"""
import json
import sys
from pathlib import Path


SAYS = ("does", "why", "gets", "gives", "fails")          # what each popover has to answer


def slows(p):
    """A way back without a last try is sound when it waits longer each time: hours, rising, up to a day at least."""
    return isinstance(p, list) and len(p) > 1 and all(type(h) is int and h > 0 for h in p) and all(a < b for a, b in zip(p, p[1:])) and p[-1] >= 24


def words(g):
    """What a reader would miss: a popover without an answer, a mark on a way that is not there, a mark that does not say whether it is in use."""
    ways, ids = {(e["from"], e["on"]) for e in g["edges"]}, {n["id"] for n in g["nodes"]}
    named = [*((n["id"], n) for n in g["nodes"]), *((f"{e['from']} {e['on']}", e) for e in g["edges"]), *((m["id"], m) for m in g.get("marks", []))]
    out = [f"{who}: nothing said under {k}" for who, x in named for k in SAYS if not x.get(k)]
    for m in g.get("marks", []):
        if "on" in m and tuple(m["on"]) not in ways or "on" not in m and m.get("near") not in ids:
            out.append(f"{m['id']}: a mark on a way or at a step that does not exist")
        if m.get("state") not in ("live", "building", "ready"):
            out.append(f"{m['id']}: neither live, being built nor ready")
    return out


def bounded(e):
    """A way that a piece of work cannot take for ever: a number of tries and what comes after them, growing pauses, or a stated reason."""
    return type(e.get("limit")) is int and e["limit"] > 0 and bool(e.get("then")) or slows(e.get("pause")) or isinstance(e.get("ends_by"), str) and bool(e["ends_by"].strip())


def after(g, e):
    """What comes after the last try of a way: (the step, does it end by itself). `then` names a step, or a mark such as "new plan" that `after` explains: where it goes back to, and what ends that."""
    mark = g.get("after", {}).get(e.get("then"))
    return (mark["to"], bounded(mark)) if mark else (e.get("then"), False)


def circles(g):
    """Each circle that is left when the bounded ways are taken out, once, however it is drawn. Where a way leads after its last try (`then`) is a way too."""
    free = {}
    for e in g["edges"]:
        then, ends = after(g, e)
        for to in [*([] if bounded(e) else [e["to"]]), *([then] if then and not ends else [])]:
            free.setdefault(e["from"], set()).add(to)
    found = {}

    def walk(at, path):
        for to in sorted(free.get(at, ())):
            if to in path:
                ring = path[path.index(to):]
                found.setdefault(frozenset(ring), [*ring, to])
            else:
                walk(to, [*path, to])
    for start in sorted(free):
        walk(start, [start])
    return list(found.values())


def reasons(g):
    """The ways back that have no last try, for whoever reads the answer: they count as sound only for the reason they give."""
    return [f"no limit, {e['from']} to {e['to']} on {e['on']}: " + (e.get("ends_by") or f"slows down, {', '.join(map(str, e['pause']))} hours") for e in g["edges"] if e.get("ends_by") or slows(e.get("pause"))] \
        + [f"no limit, {name} to {m['to']}: {m['ends_by']}" for name, m in g.get("after", {}).items() if m.get("ends_by")]


def problems(g):
    out, ids = [], {n["id"] for n in g["nodes"]}
    ways = {i: [e for e in g["edges"] if e["from"] == i] for i in ids}
    if len(ids) != len(g["nodes"]):
        out.append("two steps have the same id")
    for e in g["edges"]:
        for end in (e["from"], e["to"], after(g, e)[0] or e["to"]):
            if end not in ids:
                out.append(f"an edge names {end}, which does not exist")
    if out:
        return out
    for n in g["nodes"]:
        for r in n["results"]:
            k = sum(e["on"] == r for e in ways[n["id"]])
            if k != 1:
                out.append(f"{n['id']}: the result {r} has {k} next steps, not one")
        for e in ways[n["id"]]:
            if e["on"] not in n["results"]:
                out.append(f"{n['id']}: an edge waits for {e['on']}, which it never gives")
        if not n["results"] and n["id"] not in g["ends"]:
            out.append(f"{n['id']}: a dead end")

    def reach(start, step):
        seen, todo = set(), [start]
        while todo:
            if (x := todo.pop()) not in seen:
                seen.add(x)
                todo += step(x)
        return seen
    there = reach(g["start"], lambda x: [t for e in ways[x] for t in (e["to"], after(g, e)[0] or e["to"])])
    out += [f"{i}: nothing leads here" for i in sorted(ids - there)]
    for i in sorted(ids):
        if not reach(i, lambda x: [e["to"] for e in ways[x]]) & set(g["ends"]):
            out.append(f"{i}: no way to an end")
    for way in circles(g):
        out.append(f"{' to '.join(way)}: a circle with no limit on the tries, no growing pause and nothing said that ends it (ends_by)")
    return out


if __name__ == "__main__":
    try:
        g = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("graph.json")).read_text())
        bad = problems(g) + (words(g) if "marks" in g else [])          # a graph without marks needs no texts
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"UNKNOWN: could not read the graph ({type(e).__name__})")
        sys.exit(2)
    print("\n".join(bad) or "\n".join(["every result has a next step, every step has a way to an end, every circle has a limit or says what ends it", *reasons(g)]))
    sys.exit(bool(bad))
