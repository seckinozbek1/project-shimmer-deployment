"""Causal answers computed in Python from fields a model filled (D-S78, the causal-readiness probe).

The model reads an item's text and fills FIELD_SCHEMA's fields; nothing it writes is the answer.
This module never reads text: it reads declared fields only, so no word decides anything here
(WORDS-A) and no subject-matter vocabulary appears in it (check 174). Every variable is binary
(values 0 and 1) and every name is the model's own label, used as an opaque key.

Two kinds of fields:

- `graph_query`: variables (observed or not), cause-to-effect edges, stated probabilities (of a
  value, given other values, under an intervention or not), optional structural equations as
  truth tables, observed facts, and one query. Computed by, in order: a stated quantity; for an
  effect with no directed path, an exact structural zero; the truncated factorisation; backdoor
  adjustment; front-door adjustment; and last the instrument ratio, which assumes a homogeneous
  effect and says so on the result. A counterfactual on stated equations is abduction, action and
  prediction over every world the facts allow.
- `independence_query`: variables, whether the statements are all the relations among them, the
  dependence and independence statements, and a hypothesis. The Markov equivalence class is
  built PC-style (skeleton from the statements, colliders from the separating sets, every
  orientation enumerated with no new collider and no cycle), one member is checked against every
  statement (equivalent graphs share their separations), and the hypothesis is valid only when
  it holds in every member (Corr2Cause's label, arXiv:2306.05836 Section 3.5).

Incomplete fields, a query the graph does not identify, a numeric tie, or statements no graph
fits give a refusal with its reason, never a guess. `answer(fields)` is the one entry point.
"""
from __future__ import annotations

from itertools import combinations, product

SCHEMA_VERSION = "causal-fields-v1"
QUERY_KINDS = ("marginal", "conditional_contrast", "effect", "effect_on_treated", "natural_direct",
               "natural_indirect", "counterfactual", "adjustment_preferred")
RELATIONS = ("parent", "child", "ancestor", "descendant", "confounder", "collider")
COMPARES = ("greater", "less", "equal", "not_equal")
MAX_VARIABLES = 8
MAX_FREE_EDGES = 16
TIE = 1e-9

FIELD_SCHEMA = {
    "version": SCHEMA_VERSION,
    "graph_query": {
        "kind": "graph_query",
        "variables": "list of {name: string, observed: true or false}; every variable takes the values 0 and 1",
        "edges": "list of [cause, effect] pairs of variable names",
        "quantities": "list of {of: name, value: 0 or 1, given: {name: 0 or 1}, do: {name: 0 or 1}, p: number from 0 to 1}",
        "equations": "optional; list of {of: name, rows: list of {parents: {name: 0 or 1}, value: 0 or 1}}, one row per assignment of the variable's parents",
        "evidence": "optional; {name: 0 or 1}, the facts observed about the unit asked about",
        "query": {
            "kind": "one of " + ", ".join(QUERY_KINDS),
            "outcome": "name", "outcome_value": "0 or 1 (default 1)",
            "treatment": "name (all kinds but marginal and counterfactual)",
            "treatment_value": "0 or 1 (default 1): the treatment level the question asks about; every contrast is that level minus the other level",
            "group_value": "0 or 1 (effect_on_treated only; default treatment_value): the treatment level of the group asked about",
            "mediator": "name (natural_direct, natural_indirect)",
            "condition": "{name: 0 or 1} held fixed (conditional_contrast)",
            "intervention": "{name: 0 or 1} (counterfactual)",
            "set_a": "list of names (adjustment_preferred)", "set_b": "list of names (adjustment_preferred)",
            "compare": "greater, less, equal or not_equal: whether the question asks if the quantity is above, below, equal to or different from the reference",
            "reference": "number (required for marginal; default 0)",
        },
        "quantity": {
            "marginal": "P(outcome = outcome_value)",
            "conditional_contrast": "P(outcome = outcome_value | treatment = t, condition) - P(outcome = outcome_value | treatment = 1 - t, condition), t the treatment_value",
            "effect": "P(outcome = outcome_value | do(treatment = t)) - P(outcome = outcome_value | do(treatment = 1 - t))",
            "effect_on_treated": "for units with treatment = group_value: P(outcome = outcome_value had treatment been t) - P(outcome = outcome_value had treatment been 1 - t)",
            "natural_direct": "outcome under treatment t with the mediator as under 1 - t, minus outcome under 1 - t",
            "natural_indirect": "outcome under treatment 1 - t with the mediator as under t, minus outcome under 1 - t",
            "counterfactual": "yes when the outcome under the intervention, for the unit the evidence describes, equals outcome_value",
            "adjustment_preferred": "yes when set_a is a valid adjustment set for the effect and set_b is not",
        },
    },
    "independence_query": {
        "kind": "independence_query",
        "variables": "list of names",
        "complete": "true when the statements are all the relations among the variables",
        "statements": "list of {a: name, b: name, given: [names], independent: true or false}",
        "hypothesis": {"relation": "one of " + ", ".join(RELATIONS), "x": "name", "y": "name"},
    },
}


class Refusal(Exception):
    def __init__(self, reason, detail=""):
        super().__init__(reason)
        self.reason, self.detail = reason, detail


def _require(mapping, key, reason="fields_incomplete"):
    if not isinstance(mapping, dict) or key not in mapping or mapping[key] is None:
        raise Refusal(reason, key)
    return mapping[key]


def _bit(value, what):
    if not isinstance(value, bool) and isinstance(value, (int, float)) and value in (0, 1):
        return int(value)
    raise Refusal("value_invalid", str(what))


# ---------------------------------------------------------------------------
# graphs


class Graph:
    def __init__(self, nodes, edges):
        self.nodes = list(nodes)
        self.parents = {n: set() for n in self.nodes}
        self.children = {n: set() for n in self.nodes}
        for a, b in edges:
            if a not in self.parents or b not in self.parents:
                raise Refusal("unknown_variable", "%s -> %s" % (a, b))
            if a == b:
                raise Refusal("graph_cyclic", a)
            self.parents[b].add(a)
            self.children[a].add(b)
        if self.order() is None:
            raise Refusal("graph_cyclic")

    def edges(self):
        return [(a, b) for b in self.nodes for a in sorted(self.parents[b])]

    def order(self):
        indegree = {n: len(self.parents[n]) for n in self.nodes}
        ready = sorted(n for n in self.nodes if not indegree[n])
        out = []
        while ready:
            n = ready.pop(0)
            out.append(n)
            for c in sorted(self.children[n]):
                indegree[c] -= 1
                if not indegree[c]:
                    ready.append(c)
        return out if len(out) == len(self.nodes) else None

    def ancestors(self, xs):
        seen, stack = set(xs), list(xs)
        while stack:
            for p in self.parents[stack.pop()]:
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return seen

    def descendants(self, xs):
        seen, stack = set(xs), list(xs)
        while stack:
            for c in self.children[stack.pop()]:
                if c not in seen:
                    seen.add(c)
                    stack.append(c)
        return seen

    def has_directed_path(self, a, b, avoiding=()):
        if a in avoiding:
            return False
        seen, stack = {a}, [a]
        while stack:
            for c in self.children[stack.pop()]:
                if c == b:
                    return True
                if c not in seen and c not in avoiding:
                    seen.add(c)
                    stack.append(c)
        return False

    def without_outgoing(self, xs):
        return Graph(self.nodes, [(a, b) for a, b in self.edges() if a not in xs])

    def d_separated(self, xs, ys, zs):
        xs, ys, zs = set(xs), set(ys), set(zs)
        if xs & ys:
            return False
        keep = self.ancestors(xs | ys | zs)
        links = {n: set() for n in keep}
        for n in keep:
            ps = sorted(self.parents[n])
            for p in ps:
                links[n].add(p)
                links[p].add(n)
            for p, q in combinations(ps, 2):
                links[p].add(q)
                links[q].add(p)
        seen = set(xs - zs)
        stack = list(seen)
        while stack:
            for m in links[stack.pop()]:
                if m in zs or m in seen:
                    continue
                if m in ys:
                    return False
                seen.add(m)
                stack.append(m)
        return True


# ---------------------------------------------------------------------------
# graph queries


def _assignments(names):
    names = sorted(names)
    for values in product((0, 1), repeat=len(names)):
        yield dict(zip(names, values))


class _Model:
    def __init__(self, fields):
        variables = _require(fields, "variables")
        if not isinstance(variables, list) or not variables:
            raise Refusal("fields_incomplete", "variables")
        names, observed = [], set()
        for v in variables:
            name = _require(v, "name")
            if name in names:
                raise Refusal("variable_repeated", name)
            names.append(name)
            if v.get("observed", True) is not False:
                observed.add(name)
        if len(names) > MAX_VARIABLES:
            raise Refusal("too_many_variables", str(len(names)))
        self.graph = Graph(names, [tuple(e) for e in _require(fields, "edges") if _pair(e)])
        self.observed = observed
        self.store = {}
        for q in fields.get("quantities") or []:
            self._add(q)
        self.equations = {}
        for eq in fields.get("equations") or []:
            self._add_equation(eq)
        self.evidence = {k: _bit(v, k) for k, v in (fields.get("evidence") or {}).items()}
        for k in self.evidence:
            self._known(k)
        self.assumption = None

    def _known(self, name):
        if name not in self.graph.parents:
            raise Refusal("unknown_variable", str(name))
        return name

    def _add(self, q):
        of = self._known(_require(q, "of"))
        given = {self._known(k): _bit(v, k) for k, v in (q.get("given") or {}).items()}
        do = {self._known(k): _bit(v, k) for k, v in (q.get("do") or {}).items()}
        if of not in self.observed or any(k not in self.observed for k in list(given) + list(do)):
            raise Refusal("quantity_on_unobserved", of)
        p = _require(q, "p")
        if isinstance(p, bool) or not isinstance(p, (int, float)) or not 0.0 <= float(p) <= 1.0:
            raise Refusal("quantity_invalid", of)
        value = _bit(q.get("value", 1), of)
        p = float(p) if value == 1 else 1.0 - float(p)
        key = (of, tuple(sorted(given.items())), tuple(sorted(do.items())))
        if key in self.store and abs(self.store[key] - p) > TIE:
            raise Refusal("quantities_inconsistent", of)
        self.store[key] = p

    def _add_equation(self, eq):
        of = self._known(_require(eq, "of"))
        parents = self.graph.parents[of]
        table = {}
        for row in _require(eq, "rows"):
            assigned = {self._known(k): _bit(v, k) for k, v in (row.get("parents") or {}).items()}
            if set(assigned) != parents:
                raise Refusal("equation_mismatch", of)
            key = tuple(sorted(assigned.items()))
            value = _bit(_require(row, "value"), of)
            if table.get(key, value) != value:
                raise Refusal("equation_inconsistent", of)
            table[key] = value
        self.equations[of] = table

    # probabilities -------------------------------------------------------

    def stated(self, of, value, given, do=None):
        p = self.store.get((of, tuple(sorted(given.items())), tuple(sorted((do or {}).items()))))
        if p is None:
            return None
        return p if value == 1 else 1.0 - p

    def factorised(self, of, value, given, do=None):
        """P(of = value | given) after do, by the truncated factorisation over the ancestral set,
        or None when an ancestor is unobserved or a conditional table is not stated in full."""
        do = do or {}
        graph = Graph(self.graph.nodes, [(a, b) for a, b in self.graph.edges() if b not in do])
        nodes = graph.ancestors({of} | set(given) | set(do))
        if any(n not in self.observed for n in nodes):
            return None
        free = sorted(n for n in nodes if n not in do)
        tables = {}
        for n in free:
            for pa in _assignments(self.graph.parents[n]):
                p = self.stated(n, 1, pa)
                if p is None:
                    return None
                tables[(n, tuple(sorted(pa.items())))] = p
        top = bottom = 0.0
        for world in _assignments(free):
            world.update(do)
            if any(world[k] != v for k, v in given.items()):
                continue
            weight = 1.0
            for n in free:
                p = tables[(n, tuple(sorted((a, world[a]) for a in self.graph.parents[n])))]
                weight *= p if world[n] == 1 else 1.0 - p
            bottom += weight
            if world[of] == value:
                top += weight
        return top / bottom if bottom > 0 else None

    def observational(self, of, value, given):
        if of in given:
            return 1.0 if given[of] == value else 0.0
        p = self.stated(of, value, given)
        return p if p is not None else self.factorised(of, value, given)

    def joint(self, assignment, given):
        """P(assignment | given) by the chain rule, each factor stated or factorised."""
        p, held = 1.0, dict(given)
        for name in sorted(assignment):
            factor = self.observational(name, assignment[name], held)
            if factor is None:
                return None
            p *= factor
            held[name] = assignment[name]
        return p

    # identification ------------------------------------------------------

    def backdoor_sets(self, x, y):
        cut = self.graph.without_outgoing({x})
        banned = self.graph.descendants({x}) | {y}
        pool = sorted(n for n in self.observed if n not in banned)
        for size in range(len(pool) + 1):
            for zs in combinations(pool, size):
                if cut.d_separated({x}, {y}, zs):
                    yield list(zs)

    def valid_adjustment(self, x, y, zs):
        if any(z not in self.observed or z in (x, y) for z in zs):
            return False
        if set(zs) & self.graph.descendants({x}):
            return False
        return self.graph.without_outgoing({x}).d_separated({x}, {y}, zs)

    def adjusted(self, y, yv, x, xv, zs, weights_given=None):
        total = 0.0
        for zw in _assignments(zs):
            outcome = self.observational(y, yv, {x: xv, **zw})
            weight = self.joint(zw, weights_given or {})
            if outcome is None or weight is None:
                return None
            total += outcome * weight
        return total

    def frontdoor_sets(self, x, y):
        pool = sorted(n for n in self.observed if n not in (x, y))
        for size in range(1, len(pool) + 1):
            for ms in combinations(pool, size):
                if self.graph.has_directed_path(x, y, avoiding=set(ms)):
                    continue
                if not self.graph.without_outgoing({x}).d_separated({x}, set(ms), ()):
                    continue
                if not self.graph.without_outgoing(set(ms)).d_separated(set(ms), {y}, {x}):
                    continue
                yield list(ms)

    def frontdoor(self, y, yv, x, xv, ms):
        total = 0.0
        for mw in _assignments(ms):
            pm = self.joint(mw, {x: xv})
            if pm is None:
                return None
            inner = 0.0
            for xp in (0, 1):
                py = self.observational(y, yv, {**mw, x: xp})
                px = self.observational(x, xp, {})
                if py is None or px is None:
                    return None
                inner += py * px
            total += pm * inner
        return total

    def do(self, y, yv, x, xv):
        """P(y = yv | do(x = xv)) and the strategy that gave it, or (None, None)."""
        p = self.stated(y, yv, {}, {x: xv})
        if p is not None:
            return p, "stated"
        p = self.factorised(y, yv, {}, {x: xv})
        if p is not None:
            return p, "truncated_factorisation"
        for zs in self.backdoor_sets(x, y):
            p = self.adjusted(y, yv, x, xv, zs)
            if p is not None:
                return p, "backdoor"
        for ms in self.frontdoor_sets(x, y):
            p = self.frontdoor(y, yv, x, xv, ms)
            if p is not None:
                return p, "frontdoor"
        return None, None

    def instrument_ratio(self, x, y, yv):
        cut = self.graph.without_outgoing({x})
        for z in sorted(self.graph.parents[x]):
            if z not in self.observed or not cut.d_separated({z}, {y}, ()):
                continue
            parts = [self.observational(y, yv, {z: 1}), self.observational(y, yv, {z: 0}),
                     self.observational(x, 1, {z: 1}), self.observational(x, 1, {z: 0})]
            if None in parts or abs(parts[2] - parts[3]) <= TIE:
                continue
            self.assumption = "homogeneous_effect"
            return (parts[0] - parts[1]) / (parts[2] - parts[3])
        return None


def _pair(edge):
    if not isinstance(edge, (list, tuple)) or len(edge) != 2:
        raise Refusal("edge_invalid", str(edge))
    return True


ZERO = "no_directed_path"


def _level(q, key="treatment_value", default=1):
    return _bit(q.get(key, default), key)


def _effect(model, q):
    x, y, yv = _treatment(model, q), _outcome(model, q), _bit(q.get("outcome_value", 1), "outcome_value")
    t = _level(q)
    if not model.graph.has_directed_path(x, y):
        return 0.0, ZERO
    p1, s1 = model.do(y, yv, x, t)
    p0, s0 = model.do(y, yv, x, 1 - t)
    if p1 is not None and p0 is not None:
        return p1 - p0, s1 if s1 == s0 else s1 + "+" + s0
    ratio = model.instrument_ratio(x, y, yv)
    if ratio is not None:
        return (ratio if t == 1 else -ratio), "instrument_ratio"
    raise Refusal("not_identified", "effect")


def _effect_on_treated(model, q):
    x, y, yv = _treatment(model, q), _outcome(model, q), _bit(q.get("outcome_value", 1), "outcome_value")
    t = _level(q)
    g = _level(q, "group_value", t)
    if not model.graph.has_directed_path(x, y):
        return 0.0, ZERO
    # The group's own level is observed; the other level is adjusted within the group.
    factual = model.observational(y, yv, {x: g})
    if factual is not None:
        for zs in model.backdoor_sets(x, y):
            other = model.adjusted(y, yv, x, 1 - g, zs, weights_given={x: g})
            if other is not None:
                return ((factual - other) if t == g else (other - factual)), "backdoor"
    raise Refusal("not_identified", "effect_on_treated")


def _natural(model, q, direct):
    x, y = _treatment(model, q), _outcome(model, q)
    m = model._known(_require(q, "mediator"))
    yv = _bit(q.get("outcome_value", 1), "outcome_value")
    graph = model.graph
    if direct and not graph.has_directed_path(x, y, avoiding={m}):
        return 0.0, ZERO
    if not direct and not (graph.has_directed_path(x, m) and graph.has_directed_path(m, y)):
        return 0.0, ZERO
    banned = graph.descendants({x}) | {y, m}
    pool = sorted(n for n in model.observed if n not in banned)
    cut_x, cut_m = graph.without_outgoing({x}), graph.without_outgoing({m})
    for size in range(len(pool) + 1):
        for ws in combinations(pool, size):
            if not (cut_x.d_separated({x}, {y}, ws) and cut_x.d_separated({x}, {m}, ws)
                    and cut_m.d_separated({m}, {y}, set(ws) | {x})):
                continue
            value = _mediation(model, x, y, yv, m, list(ws), direct, _level(q))
            if value is not None:
                return value, "mediation_formula"
    raise Refusal("not_identified", "natural_direct" if direct else "natural_indirect")


def _mediation(model, x, y, yv, m, ws, direct, t=1):
    """t is the treatment level asked about and 1 - t the reference level."""
    total = 0.0
    for ww in _assignments(ws):
        pw = model.joint(ww, {})
        if pw is None:
            return None
        for mv in (0, 1):
            m1 = model.observational(m, mv, {x: t, **ww})
            m0 = model.observational(m, mv, {x: 1 - t, **ww})
            y1 = model.observational(y, yv, {x: t, m: mv, **ww})
            y0 = model.observational(y, yv, {x: 1 - t, m: mv, **ww})
            if direct:
                if None in (m0, y1, y0):
                    return None
                total += pw * (y1 - y0) * m0
            else:
                if None in (m1, m0, y0):
                    return None
                total += pw * y0 * (m1 - m0)
    return total


def _counterfactual(model, q):
    y = _outcome(model, q)
    intervention = {model._known(k): _bit(v, k) for k, v in (_require(q, "intervention") or {}).items()}
    if not intervention:
        raise Refusal("fields_incomplete", "intervention")
    graph = model.graph
    roots = [n for n in graph.order() if not graph.parents[n]]
    unknown = [r for r in roots if r not in model.evidence]
    outcomes = set()
    for guess in _assignments(unknown):
        start = {r: model.evidence.get(r, guess.get(r)) for r in roots}
        world = _propagate(model, start, {})
        if any(world[k] != v for k, v in model.evidence.items()):
            continue
        outcomes.add(_propagate(model, start, intervention)[y])
    if not outcomes:
        raise Refusal("evidence_inconsistent")
    if len(outcomes) > 1:
        raise Refusal("not_determined", "counterfactual")
    return float(outcomes.pop()), "abduction_action_prediction"


def _propagate(model, roots, intervention):
    world = dict(roots)
    world.update(intervention)
    for n in model.graph.order():
        if n in intervention or n in roots:
            continue
        table = model.equations.get(n)
        if table is None:
            raise Refusal("equation_missing", n)
        key = tuple(sorted((p, world[p]) for p in model.graph.parents[n]))
        if key not in table:
            raise Refusal("equation_incomplete", n)
        world[n] = table[key]
    return world


def _treatment(model, q):
    return model._known(_require(q, "treatment"))


def _outcome(model, q):
    return model._known(_require(q, "outcome"))


def _compared(value, reference, compare, structural, kind):
    """The question's comparison. Equality is exact for a structural zero and within TIE from
    stated numbers; above or below within TIE of the reference is a tie, refused rather than
    decided by rounding."""
    equal = (value == reference) if structural else abs(value - reference) <= TIE
    if compare == "equal":
        return equal
    if compare == "not_equal":
        return not equal
    if equal and not structural:
        raise Refusal("tie", kind)
    return value > reference if compare == "greater" else value < reference


def _graph_answer(fields):
    model = _Model(fields)
    q = _require(fields, "query")
    kind = _require(q, "kind")
    if kind not in QUERY_KINDS:
        raise Refusal("unknown_kind", str(kind))
    if kind == "adjustment_preferred":
        x, y = _treatment(model, q), _outcome(model, q)
        a = model.valid_adjustment(x, y, [model._known(n) for n in _require(q, "set_a")])
        b = model.valid_adjustment(x, y, [model._known(n) for n in _require(q, "set_b")])
        if a == b:
            raise Refusal("adjustment_sets_undecided")
        return {"answer": "yes" if a else "no", "quantity": None, "strategy": "backdoor_criterion"}
    if kind == "counterfactual":
        value, strategy = _counterfactual(model, q)
        wanted = _bit(q.get("outcome_value", 1), "outcome_value")
        return {"answer": "yes" if int(value) == wanted else "no", "quantity": value, "strategy": strategy}
    compare = _require(q, "compare")
    if compare not in COMPARES:
        raise Refusal("compare_invalid", str(compare))
    if kind == "marginal":
        reference = _require(q, "reference")
        y = _outcome(model, q)
        value = model.observational(y, _bit(q.get("outcome_value", 1), "outcome_value"), {})
        if value is None:
            raise Refusal("quantities_missing", "marginal")
        strategy = "observational"
    else:
        reference = q.get("reference", 0)
        if kind == "conditional_contrast":
            x, y = _treatment(model, q), _outcome(model, q)
            yv = _bit(q.get("outcome_value", 1), "outcome_value")
            held = {model._known(k): _bit(v, k) for k, v in (q.get("condition") or {}).items()}
            t = _level(q)
            hi, lo = model.observational(y, yv, {**held, x: t}), model.observational(y, yv, {**held, x: 1 - t})
            if hi is None or lo is None:
                raise Refusal("quantities_missing", "conditional_contrast")
            value, strategy = hi - lo, "observational"
        elif kind == "effect":
            value, strategy = _effect(model, q)
        elif kind == "effect_on_treated":
            value, strategy = _effect_on_treated(model, q)
        else:
            value, strategy = _natural(model, q, kind == "natural_direct")
    if isinstance(reference, bool) or not isinstance(reference, (int, float)):
        raise Refusal("reference_invalid")
    result = {"answer": "yes" if _compared(value, reference, compare, strategy == ZERO, kind) else "no",
              "quantity": value, "strategy": strategy}
    if model.assumption:
        result["assumption"] = model.assumption
    return result


# ---------------------------------------------------------------------------
# independence queries


def _independence_answer(fields):
    names = _require(fields, "variables")
    if not isinstance(names, list) or len(names) < 2 or len(set(names)) != len(names):
        raise Refusal("fields_incomplete", "variables")
    if len(names) > MAX_VARIABLES:
        raise Refusal("too_many_variables", str(len(names)))
    complete = _declared_complete(fields)
    stated = {}
    for s in _require(fields, "statements"):
        a, b = _require(s, "a"), _require(s, "b")
        given = frozenset(_require(s, "given") if "given" in s else ())
        if a not in names or b not in names or a == b or not given <= set(names) or {a, b} & given:
            raise Refusal("statement_invalid", "%s %s" % (a, b))
        independent = _require(s, "independent")
        if not isinstance(independent, bool):
            raise Refusal("statement_invalid", "independent")
        key = (frozenset((a, b)), given)
        if stated.get(key, independent) != independent:
            raise Refusal("statements_inconsistent", "%s %s" % (a, b))
        stated[key] = independent
    hyp = _require(fields, "hypothesis")
    relation, x, y = _require(hyp, "relation"), _require(hyp, "x"), _require(hyp, "y")
    if relation not in RELATIONS:
        raise Refusal("unknown_relation", str(relation))
    if x not in names or y not in names or x == y:
        raise Refusal("unknown_variable", "%s %s" % (x, y))

    def independent(a, b, given):
        key = (frozenset((a, b)), frozenset(given))
        if key in stated:
            return stated[key]
        if complete:
            return False
        raise Refusal("statement_missing", "%s %s" % (a, b))

    members = equivalence_class(names, independent)
    _fits(members[0], names, stated, complete, independent)
    holds = [_relation_holds(g, relation, x, y) for g in members]
    return {"answer": "yes" if valid_in_every(holds) else "no", "quantity": sum(holds) / len(holds),
            "strategy": "equivalence_class", "class_size": len(members)}


def _declared_complete(fields):
    """Closed world only when the fields say so: an unstated pair is then dependent."""
    return fields.get("complete") is True


def _fits(graph, names, stated, complete, independent):
    """One member checked against every statement (all pairs and sets under a complete
    declaration, the stated ones otherwise); equivalent graphs share their separations."""
    for a, b in combinations(names, 2):
        others = [n for n in names if n not in (a, b)]
        for size in range(len(others) + 1):
            for given in combinations(others, size):
                if (frozenset((a, b)), frozenset(given)) not in stated and not complete:
                    continue
                if graph.d_separated({a}, {b}, given) != independent(a, b, given):
                    raise Refusal("no_graph_fits", "%s %s" % (a, b))


def valid_in_every(holds):
    """Corr2Cause's label: valid only when the hypothesis holds in every member of the class."""
    return all(holds)


def equivalence_class(names, independent):
    """Every graph with the skeleton and the colliders the statements give (PC-style), or a
    refusal when none exists or the search is too large."""
    adjacent, sepset = set(), {}
    for a, b in combinations(names, 2):
        others = [n for n in names if n not in (a, b)]
        found = None
        for size in range(len(others) + 1):
            for given in combinations(others, size):
                if independent(a, b, given):
                    found = set(given)
                    break
            if found is not None:
                break
        if found is None:
            adjacent.add(frozenset((a, b)))
        else:
            sepset[frozenset((a, b))] = found
    colliders = set()
    for a, b in combinations(names, 2):
        if frozenset((a, b)) in adjacent:
            continue
        for c in names:
            if c in (a, b):
                continue
            if frozenset((a, c)) in adjacent and frozenset((b, c)) in adjacent and c not in sepset[frozenset((a, b))]:
                colliders.add((a, c))
                colliders.add((b, c))
    fixed = {}
    for a, c in colliders:
        if fixed.get(frozenset((a, c)), (a, c)) != (a, c):
            raise Refusal("no_graph_fits", "colliders conflict")
        fixed[frozenset((a, c))] = (a, c)
    free = sorted((tuple(sorted(e)) for e in adjacent if e not in fixed))
    if len(free) > MAX_FREE_EDGES:
        raise Refusal("search_too_large", str(len(free)))
    members = []
    for flips in product((False, True), repeat=len(free)):
        edges = list(fixed.values()) + [(b, a) if flip else (a, b) for (a, b), flip in zip(free, flips)]
        try:
            graph = Graph(names, edges)
        except Refusal:
            continue
        if _colliders(graph) == colliders:
            members.append(graph)
    if not members:
        raise Refusal("no_graph_fits", "no orientation")
    return members


def _colliders(graph):
    found = set()
    for c in graph.nodes:
        for a, b in combinations(sorted(graph.parents[c]), 2):
            if a not in graph.parents[b] and b not in graph.parents[a]:
                found.add((a, c))
                found.add((b, c))
    return found


def _relation_holds(graph, relation, x, y):
    """The paper's six relations (arXiv:2306.05836 v3, Section 2.1 and Table 2, read 9 November
    2026): "a parent of X_j if there is a directed edge X_i -> X_j"; a confounder "(i.e., common
    cause) if X_k is a parent of both X_i and X_j"; a collider "(i.e., common effect) if X_k is a
    child of both". Table 2's Is-Ancestor hypothesis reads "{Var i} causes something else which
    causes {Var j}" and Is-Descendant "{Var j} is a cause for {Var i}, but not a direct one", so an
    ancestor (descendant) here excludes a parent (child); child and descendant are the reverse."""
    if relation == "parent":
        return x in graph.parents[y]
    if relation == "child":
        return y in graph.parents[x]
    if relation == "ancestor":
        return graph.has_directed_path(x, y) and x not in graph.parents[y]
    if relation == "descendant":
        return graph.has_directed_path(y, x) and y not in graph.parents[x]
    if relation == "confounder":
        return bool(graph.parents[x] & graph.parents[y])
    return bool(graph.children[x] & graph.children[y])


# ---------------------------------------------------------------------------


def answer(fields):
    """The computed answer for one item's fields: `answer` yes or no (for an independence query,
    yes means the hypothesis is valid), or `refused` with its reason. Never a guess."""
    base = {"schema": SCHEMA_VERSION, "answer": None, "refused": None, "detail": "", "quantity": None,
            "strategy": None}
    try:
        kind = _require(fields, "kind")
        if kind == "graph_query":
            return {**base, **_graph_answer(fields)}
        if kind == "independence_query":
            return {**base, **_independence_answer(fields)}
        raise Refusal("unknown_kind", str(kind))
    except Refusal as exc:
        return {**base, "refused": exc.reason, "detail": exc.detail}
    except (TypeError, AttributeError, ValueError) as exc:
        return {**base, "refused": "fields_malformed", "detail": type(exc).__name__}
