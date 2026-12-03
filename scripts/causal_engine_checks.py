"""Module check: the causal engine of the causal-readiness probe (D-S78). No model, no data.

Every fixture below is INVENTED for this file (variables named by letters, numbers chosen so
each formula's value can be worked by hand); none comes from CLadder, Corr2Cause or any item of
theirs. Each proof is neutralise, fail, restore, pass (scripts/effect_proof.py):

1. A marginal by the factorisation of stated tables.
2. A conditional contrast holding a third variable fixed.
3. An effect by backdoor adjustment past an unobserved variable (value worked by hand).
4. An effect by front-door adjustment (value worked by hand).
5. An effect the graph does not identify is refused, never answered from the association.
6. An effect with no directed path is an exact zero, answered no, not refused as a tie.
7. A numeric tie is refused.
8. The effect on the treated by backdoor adjustment.
9. Natural direct and indirect effects by the mediation formula.
10. A counterfactual on stated equations: abduction from the facts, and refused when the facts
    leave the outcome open.
11. The backdoor criterion decides between two candidate sets.
12. Incomplete fields are refused.
13. An independence query: valid only when the hypothesis holds in every member of the class.
14. Statements no graph fits are refused.
15. With the statements not declared complete, a statement the search needs is refused.
16. The instrument ratio, with the homogeneity assumption it rests on named on the result.
17. The treatment level asked about: an effect of the level 0, and the effect on the group at 0.
18. Equal and not equal: "does X not affect Y" on an exact structural zero, and "does X affect Y".
19. Child, ancestor (excluding parents), descendant (excluding children) and confounder (a common
    parent), each proved by changing that relation alone; the mediation fixture has an
    interaction, so a swapped reference level changes both natural effects.
"""
import contextlib
import sys
from itertools import combinations
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import causal_engine as ce  # noqa: E402
from effect_proof import prove_effect  # noqa: E402


def _vars(*names, hidden=()):
    return [{"name": n, "observed": n not in hidden} for n in names]


def _q(of, p, given=None, do=None, value=1):
    return {"of": of, "value": value, "given": given or {}, "do": do or {}, "p": p}


def _graph(variables, edges, quantities, query, **extra):
    return {"kind": "graph_query", "variables": variables, "edges": edges, "quantities": quantities,
            "query": query, **extra}


def _table(of, parents, values):
    """Stated P(of = 1 | parents) for each parent assignment, `values` keyed by value tuples."""
    return [_q(of, p, dict(zip(parents, key))) for key, p in values.items()]


def _effect_query(kind="effect", **more):
    return {"kind": kind, "treatment": "X", "outcome": "Y", "compare": "greater", **more}


def _short(result):
    keep = ("answer", "refused", "strategy")
    out = {k: result.get(k) for k in keep}
    if isinstance(result.get("quantity"), float):
        out["quantity"] = round(result["quantity"], 6)
    return out


MARGINAL = _graph(_vars("A", "B"), [["A", "B"]], [_q("A", .6)] + _table("B", ["A"], {(1,): .7, (0,): .3}),
                  {"kind": "marginal", "outcome": "B", "compare": "greater", "reference": .5})
# P(B=1) = .6 x .7 + .4 x .3 = .54

CONTRAST = _graph(_vars("X", "Y", "Z"), [["X", "Z"], ["Y", "Z"]],
                  [_q("Y", .3, {"X": 1, "Z": 1}), _q("Y", .5, {"X": 0, "Z": 1})],
                  {"kind": "conditional_contrast", "treatment": "X", "outcome": "Y", "condition": {"Z": 1},
                   "compare": "less"})

BACKDOOR = _graph(_vars("U", "Z", "X", "Y", hidden=("U",)), [["U", "X"], ["U", "Z"], ["Z", "Y"], ["X", "Y"]],
                  [_q("Z", .4)] + _table("Y", ["X", "Z"], {(1, 1): .8, (1, 0): .5, (0, 1): .6, (0, 0): .2}),
                  _effect_query())
# (.8 x .4 + .5 x .6) - (.6 x .4 + .2 x .6) = .62 - .36 = .26

FRONTDOOR = _graph(_vars("U", "X", "M", "Y", hidden=("U",)), [["U", "X"], ["U", "Y"], ["X", "M"], ["M", "Y"]],
                   [_q("X", .5)] + _table("M", ["X"], {(1,): .9, (0,): .2})
                   + _table("Y", ["M", "X"], {(1, 1): .7, (1, 0): .6, (0, 1): .3, (0, 0): .1}),
                   _effect_query())
# do(X=1): .9 x .65 + .1 x .2 = .605; do(X=0): .2 x .65 + .8 x .2 = .29; effect .315

CONFOUNDED = _graph(_vars("U", "X", "Y", hidden=("U",)), [["U", "X"], ["U", "Y"], ["X", "Y"]],
                    [_q("X", .5)] + _table("Y", ["X"], {(1,): .7, (0,): .3}), _effect_query())

NO_PATH = _graph(_vars("X", "Y", "Z"), [["X", "Z"], ["Y", "Z"]],
                 [_q("Z", .9, {"X": 1, "Y": 1})], _effect_query())

TIED = _graph(_vars("X", "Y"), [["X", "Y"]], [_q("X", .5)] + _table("Y", ["X"], {(1,): .4, (0,): .4}),
              _effect_query())

TREATED = _graph(_vars("Z", "X", "Y"), [["Z", "X"], ["Z", "Y"], ["X", "Y"]],
                 [_q("Z", .5)] + _table("X", ["Z"], {(1,): .8, (0,): .2})
                 + _table("Y", ["X", "Z"], {(1, 1): .9, (1, 0): .6, (0, 1): .5, (0, 0): .1}),
                 _effect_query("effect_on_treated"))
# P(Z=1|X=1) = .4 / .5 = .8; P(Y|X=1) = .9 x .8 + .6 x .2 = .84;
# untreated counterfactual .5 x .8 + .1 x .2 = .42; effect on the treated .42

MEDIATION_TABLES = (_table("M", ["X"], {(1,): .7, (0,): .2})
                    + _table("Y", ["X", "M"], {(1, 1): .95, (1, 0): .5, (0, 1): .6, (0, 0): .2})
                    + [_q("X", .5)])


def _mediation(kind):
    return _graph(_vars("X", "M", "Y"), [["X", "M"], ["M", "Y"], ["X", "Y"]], MEDIATION_TABLES,
                  _effect_query(kind, mediator="M"))
# X and M interact (the M contrast is .45 under X = 1 and .4 under X = 0), so the reference level
# matters. Direct: (.95 - .6) x .2 + (.5 - .2) x .8 = .31 (with the weights of X = 1 instead,
# .335); indirect: .6 x (.7 - .2) + .2 x (.3 - .8) = .2 (with the outcomes of X = 1, .225).

INSTRUMENT = _graph(_vars("Z", "U", "X", "Y", hidden=("U",)), [["Z", "X"], ["U", "X"], ["U", "Y"], ["X", "Y"]],
                    _table("Y", ["Z"], {(1,): .6, (0,): .4}) + _table("X", ["Z"], {(1,): .8, (0,): .3}),
                    _effect_query())
# (.6 - .4) / (.8 - .3) = .4, under the homogeneity the result names

REVERSED = dict(BACKDOOR, query=_effect_query(treatment_value=0))
TREATED_GROUP0 = dict(TREATED, query=_effect_query("effect_on_treated", group_value=0))
# P(Z=1|X=0) = .2 x .5 / .5 = .2; had X been 1: .9 x .2 + .6 x .8 = .66; P(Y|X=0) = .5 x .2 + .1 x .8 = .18; .48
NOT_AFFECT = dict(NO_PATH, query=_effect_query(compare="equal"))
AFFECTS = dict(BACKDOOR, query=_effect_query(compare="not_equal"))
EQUAL_FROM_NUMBERS = dict(TIED, query=_effect_query(compare="equal"))   # 0 from stated numbers, no structural zero
AFFECTS_NEGATIVELY = dict(BACKDOOR, query=_effect_query(compare="not_equal", treatment_value=0))   # -.26: not equal, not greater


EQUATIONS = [{"of": "Y", "rows": [{"parents": {"X": 1}, "value": 1}, {"parents": {"X": 0}, "value": 0}]},
             {"of": "W", "rows": [{"parents": {"Y": 1, "V": 1}, "value": 1}, {"parents": {"Y": 1, "V": 0}, "value": 0},
                                  {"parents": {"Y": 0, "V": 1}, "value": 0}, {"parents": {"Y": 0, "V": 0}, "value": 0}]}]


def _counterfactual(evidence):
    return _graph(_vars("X", "V", "Y", "W"), [["X", "Y"], ["Y", "W"], ["V", "W"]], [],
                  {"kind": "counterfactual", "outcome": "W", "outcome_value": 1, "intervention": {"X": 1}},
                  equations=EQUATIONS, evidence=evidence)
# W = Y and V, Y = X. Seen W = 1, so X = 1 and V = 1. Seen X = 0 only: V is open, so W under X = 1 is open.


ADJUST = _graph(_vars("Z", "X", "M", "Y"), [["Z", "X"], ["Z", "Y"], ["X", "M"], ["M", "Y"]], [],
                {"kind": "adjustment_preferred", "treatment": "X", "outcome": "Y", "set_a": ["Z"], "set_b": []})


def _independence(statements, relation, x, y, complete=True, variables=("A", "B", "C")):
    return {"kind": "independence_query", "variables": list(variables), "complete": complete,
            "statements": [{"a": a, "b": b, "given": list(g), "independent": i} for a, b, g, i in statements],
            "hypothesis": {"relation": relation, "x": x, "y": y}}


def _from_graph(names, edges, relation, x, y):
    """Every independence an invented graph implies, as complete statements (d-separation read
    off that graph by the module's own reader, which the other proofs hold)."""
    graph = ce.Graph(names, edges)
    statements = []
    for a_, b_ in combinations(names, 2):
        others = [n for n in names if n not in (a_, b_)]
        for size in range(len(others) + 1):
            for given in combinations(others, size):
                if graph.d_separated({a_}, {b_}, given):
                    statements.append((a_, b_, given, True))
    return _independence(statements, relation, x, y, variables=names)


# A -> C <- B, C -> D: one member (the collider compels C -> D)
LONG = (["A", "B", "C", "D"], [["A", "C"], ["B", "C"], ["C", "D"]])
# P -> C <- Q, C -> A, C -> B: one member, C a common parent of A and B
COMMON = (["P", "Q", "C", "A", "B"], [["P", "C"], ["Q", "C"], ["C", "A"], ["C", "B"]])
# P -> Z <- Q, Z -> C, C -> A, Z -> B: one member; Z is an ancestor of A and a parent of B, no common parent
ANCESTOR_ONLY = (["P", "Q", "Z", "C", "A", "B"], [["P", "Z"], ["Q", "Z"], ["Z", "C"], ["C", "A"], ["Z", "B"]])
# A <- C -> B alone: three members, C a common parent in one of them
FORK = (["A", "B", "C"], [["C", "A"], ["C", "B"]])


def _relations():
    cases = [(LONG, "child", "C", "A"), (LONG, "child", "A", "C"), (LONG, "ancestor", "A", "D"),
             (LONG, "ancestor", "A", "C"), (LONG, "descendant", "D", "A"), (LONG, "descendant", "C", "A"),
             (COMMON, "confounder", "A", "B"), (COMMON, "collider", "A", "B"), (FORK, "confounder", "A", "B"),
             (ANCESTOR_ONLY, "confounder", "A", "B")]
    return [ce.answer(_from_graph(*graph, relation, x, y))["answer"] for graph, relation, x, y in cases]


def _one_relation_changed(name, wrong):
    def holds(graph, relation, x, y, real=ce._relation_holds):
        return wrong(graph, x, y) if relation == name else real(graph, relation, x, y)
    return lambda: _attr(ce, "_relation_holds", holds)


COLLIDER = _independence([("A", "B", (), True)], "collider", "A", "B")
CHAIN = _independence([("A", "C", ("B",), True)], "parent", "A", "B")
UNFIT = _independence([("A", "B", (), True), ("A", "B", ("C",), True)], "collider", "A", "B")
OPEN = _independence([("A", "B", (), True)], "collider", "A", "B", complete=False)


@contextlib.contextmanager
def _attr(obj, name, value):
    with patch.object(obj, name, value):
        yield


def _no_sets(*a, **k):
    return iter(())


def _association_guess(self, y, yv, x, xv):
    return self.observational(y, yv, {x: xv}), "association"


def _keep_every_world(model, roots, intervention):
    world = dict(roots)
    world.update(intervention)
    for n in model.graph.order():
        if n not in world:
            table = model.equations.get(n) or {}
            world[n] = table.get(tuple(sorted((p, world[p]) for p in model.graph.parents[n])), 0)
    if not intervention:
        world.update(model.evidence)
    return world


def _proofs():
    a = ce.answer
    return [
        ("marginal by factorisation", lambda: _short(a(MARGINAL)),
         {"answer": "yes", "refused": None, "strategy": "observational", "quantity": .54},
         lambda: _attr(ce._Model, "factorised", lambda self, *x, **k: None)),
        ("conditional contrast", lambda: _short(a(CONTRAST)),
         {"answer": "yes", "refused": None, "strategy": "observational", "quantity": -.2},
         lambda: _attr(ce._Model, "observational", lambda self, of, value, given: self.stated(of, value, {}))),
        ("backdoor", lambda: _short(a(BACKDOOR)),
         {"answer": "yes", "refused": None, "strategy": "backdoor", "quantity": .26},
         lambda: _attr(ce._Model, "backdoor_sets", _no_sets)),
        ("front door", lambda: _short(a(FRONTDOOR)),
         {"answer": "yes", "refused": None, "strategy": "frontdoor", "quantity": .315},
         lambda: _attr(ce._Model, "frontdoor_sets", _no_sets)),
        ("not identified is refused", lambda: _short(a(CONFOUNDED)),
         {"answer": None, "refused": "not_identified", "strategy": None},
         lambda: _attr(ce._Model, "do", _association_guess)),
        ("no directed path is an exact zero", lambda: _short(a(NO_PATH)),
         {"answer": "no", "refused": None, "strategy": "no_directed_path", "quantity": 0.0},
         lambda: _attr(ce.Graph, "has_directed_path", lambda self, a, b, avoiding=(): True)),
        ("a tie is refused", lambda: _short(a(TIED)),
         {"answer": None, "refused": "tie", "strategy": None},
         lambda: _attr(ce, "TIE", -1.0)),
        ("effect on the treated", lambda: _short(a(TREATED)),
         {"answer": "yes", "refused": None, "strategy": "backdoor", "quantity": .42},
         lambda: _attr(ce._Model, "adjusted",
                       lambda self, y, yv, x, xv, zs, weights_given=None, real=ce._Model.adjusted:
                       real(self, y, yv, x, xv, zs, None))),
        ("natural direct and indirect", lambda: [_short(a(_mediation("natural_direct"))),
                                                 _short(a(_mediation("natural_indirect")))],
         [{"answer": "yes", "refused": None, "strategy": "mediation_formula", "quantity": .31},
          {"answer": "yes", "refused": None, "strategy": "mediation_formula", "quantity": .2}],
         lambda: _attr(ce, "_mediation", lambda model, x, y, yv, m, ws, direct, t=1, real=ce._mediation:
                       None if real(model, x, y, yv, m, ws, direct, t) is None else
                       -real(model, x, y, yv, m, ws, direct, 1 - t))),
        ("the instrument ratio and its assumption", lambda: dict(_short(a(INSTRUMENT)), assumption=a(INSTRUMENT).get("assumption")),
         {"answer": "yes", "refused": None, "strategy": "instrument_ratio", "quantity": .4, "assumption": "homogeneous_effect"},
         lambda: _attr(ce._Model, "instrument_ratio", lambda self, x, y, yv: None)),
        ("the treatment level asked about", lambda: [_short(a(REVERSED)), _short(a(TREATED_GROUP0))],
         [{"answer": "no", "refused": None, "strategy": "backdoor", "quantity": -.26},
          {"answer": "yes", "refused": None, "strategy": "backdoor", "quantity": .48}],
         lambda: _attr(ce, "_level", lambda q, key="treatment_value", default=1: 1)),
        ("equal on stated numbers, within the tie margin", lambda: _short(a(EQUAL_FROM_NUMBERS)),
         {"answer": "yes", "refused": None, "strategy": "truncated_factorisation", "quantity": 0.0},
         lambda: _attr(ce, "_compared", lambda value, reference, compare, structural, kind, real=ce._compared:
                       (structural and value == reference) if compare == "equal" else real(value, reference, compare, structural, kind))),
        ("not equal is not greater", lambda: _short(a(AFFECTS_NEGATIVELY)),
         {"answer": "yes", "refused": None, "strategy": "backdoor", "quantity": -.26},
         lambda: _attr(ce, "_compared", lambda value, reference, compare, structural, kind, real=ce._compared:
                       real(value, reference, "greater" if compare == "not_equal" else compare, structural, kind))),
        ("equal and not equal", lambda: [_short(a(NOT_AFFECT)), _short(a(AFFECTS))],
         [{"answer": "yes", "refused": None, "strategy": "no_directed_path", "quantity": 0.0},
          {"answer": "yes", "refused": None, "strategy": "backdoor", "quantity": .26}],
         lambda: _attr(ce, "_compared", lambda value, reference, compare, structural, kind, real=ce._compared:
                       real(value, reference, "less" if compare in ("equal", "not_equal") else compare, structural, kind))),
        ("counterfactual by abduction", lambda: [_short(a(_counterfactual({"W": 1}))),
                                                 _short(a(_counterfactual({"X": 0})))],
         [{"answer": "yes", "refused": None, "strategy": "abduction_action_prediction", "quantity": 1.0},
          {"answer": None, "refused": "not_determined", "strategy": None}],
         lambda: _attr(ce, "_propagate", _keep_every_world)),
        ("backdoor criterion between two sets", lambda: _short(a(ADJUST)),
         {"answer": "yes", "refused": None, "strategy": "backdoor_criterion"},
         lambda: _attr(ce._Model, "valid_adjustment",
                       lambda self, x, y, zs: not set(zs) & self.graph.descendants({x}))),
        ("incomplete fields", lambda: [_short(a({k: v for k, v in BACKDOOR.items() if k != "query"})),
                                       _short(a({**BACKDOOR, "query": {"kind": "effect", "outcome": "Y", "compare": "greater"}}))],
         [{"answer": None, "refused": "fields_incomplete", "strategy": None}] * 2,
         lambda: _attr(ce, "_require", lambda mapping, key, reason="": (mapping or {}).get(key) or "X")),
        ("valid only in every member", lambda: [_short(a(COLLIDER)), _short(a(CHAIN))],
         [{"answer": "yes", "refused": None, "strategy": "equivalence_class", "quantity": 1.0},
          {"answer": "no", "refused": None, "strategy": "equivalence_class", "quantity": .333333}],
         lambda: _attr(ce, "valid_in_every", any)),
        ("child, ancestor, descendant, confounder", _relations,
         ["yes", "no", "yes", "no", "yes", "no", "yes", "no", "no", "no"],
         lambda: _attr(ce, "valid_in_every", any)),
        ("a child is the other's", _relations, ["yes", "no", "yes", "no", "yes", "no", "yes", "no", "no", "no"],
         _one_relation_changed("child", lambda g, x, y: x in g.parents[y])),
        ("an ancestor excludes parents", _relations, ["yes", "no", "yes", "no", "yes", "no", "yes", "no", "no", "no"],
         _one_relation_changed("ancestor", lambda g, x, y: g.has_directed_path(x, y))),
        ("a descendant excludes children", _relations, ["yes", "no", "yes", "no", "yes", "no", "yes", "no", "no", "no"],
         _one_relation_changed("descendant", lambda g, x, y: g.has_directed_path(y, x))),
        ("a confounder is a common parent, not a common ancestor", _relations,
         ["yes", "no", "yes", "no", "yes", "no", "yes", "no", "no", "no"],
         _one_relation_changed("confounder", lambda g, x, y: bool((g.ancestors({x}) - {x}) & (g.ancestors({y}) - {y})))),
        ("a confounder is a common parent", _relations, ["yes", "no", "yes", "no", "yes", "no", "yes", "no", "no", "no"],
         _one_relation_changed("confounder", lambda g, x, y: bool(g.children[x] & g.children[y]))),
        ("no graph fits", lambda: _short(a(UNFIT)),
         {"answer": None, "refused": "no_graph_fits", "strategy": None},
         lambda: _attr(ce, "_fits", lambda *a: None)),
        ("a needed statement missing", lambda: _short(a(OPEN)),
         {"answer": None, "refused": "statement_missing", "strategy": None},
         lambda: _attr(ce, "_declared_complete", lambda fields: True)),
    ]


def run_checks():
    results = []
    for name, observe, expected, neutralise in _proofs():
        results.append(prove_effect(name=name, validate=lambda: ce.SCHEMA_VERSION == "causal-fields-v1",
                                    observe=observe,
                                    check=lambda observe=observe, expected=expected, name=name:
                                    ("PASS" if observe() == expected else "FAIL", name),
                                    neutralise=neutralise))
    return "PASS", ("%d proofs, each neutralise, fail, restore, pass, on invented fixtures (no model, no data): "
                    "factorisation, a held contrast, backdoor and front-door adjustment worked by hand, refusal "
                    "of an unidentified effect, an exact structural zero, a tie refused, the effect on the "
                    "treated, natural direct and indirect effects, a counterfactual by abduction and its "
                    "refusal, the backdoor criterion, incomplete fields refused, validity over the whole "
                    "equivalence class, statements no graph fits, a missing statement, the instrument ratio and its "
                    "assumption, the treatment level and the group asked about, equal and not equal, and the "
                    "four other relations each alone") % len(results)


if __name__ == "__main__":
    print(run_checks())
