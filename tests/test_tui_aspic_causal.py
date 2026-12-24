"""Smoke tests for the TUI ASPIC+ / causal render helpers.

These test the pure text renderers, which do not require a running Textual
application.  The panel widgets are thin wrappers around these renderers.
"""

from __future__ import annotations

import pytest

from jiminy.aspic.explanations import explain_conclusion
from jiminy.aspic.language import (
    Contrariness,
    DefeasibleRule,
    KnowledgeBase,
)
from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.causes import causal_explanation
from jiminy.causal.model import CausalModel, StructuralEquation, Variable

from tui.app.aspic_causal_render import (
    render_argumentative_explanation,
    render_aspic_framework,
    render_causal_explanation,
    render_causal_model,
    render_explanation_comparison,
)


def small_theory():
    return ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        [
            DefeasibleRule("d1", ["p"], "q"),
            DefeasibleRule("d2", ["p"], "r"),
        ],
        contrariness=Contrariness([("q", "r"), ("r", "q")]),
    )


def forest_fire_model():
    return CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L or M")],
        name="forest_fire",
    )


def test_render_aspic_framework_has_expected_sections():
    text = render_aspic_framework(small_theory(), semantics="preferred")
    assert "ASPIC+ ARGUMENTATION FRAMEWORK" in text
    assert "ARGUMENTS" in text
    assert "ATTACKS" in text
    assert "DEFEATS" in text
    assert "EXTENSIONS" in text
    assert "q" in text and "r" in text


def test_render_causal_model_has_expected_sections():
    model = forest_fire_model()
    text = render_causal_model(model, exogenous={"L": 1, "M": 1})
    assert "CAUSAL MODEL" in text
    assert "VARIABLES" in text
    assert "EDGES" in text
    assert "EQUATIONS" in text
    assert "L -> F" in text
    assert "M -> F" in text
    assert "F = L or M" in text
    assert "F=1" in text


def test_render_argumentative_explanation_is_labeled():
    theory = small_theory()
    explanation = explain_conclusion(theory, "q", semantics="preferred")
    text = render_argumentative_explanation(explanation)
    assert "ARGUMENTATIVE EXPLANATION" in text
    assert "q" in text
    assert "CAUSAL EXPLANATION" not in text


def test_render_causal_explanation_is_labeled():
    model = forest_fire_model()
    explanation = causal_explanation(model, {"L": 1, "M": 1}, "F", 1)
    text = render_causal_explanation(explanation)
    assert "CAUSAL EXPLANATION" in text
    assert "responsibility" in text.lower()
    assert "cause" in text.lower()
    assert "ARGUMENTATIVE EXPLANATION" not in text


def test_render_explanation_comparison_distinguishes_paradigms():
    theory = small_theory()
    model = forest_fire_model()
    argumentative = explain_conclusion(theory, "q", semantics="preferred")
    causal = causal_explanation(model, {"L": 1, "M": 1}, "F", 1)
    text = render_explanation_comparison(argumentative, causal)
    assert "ARGUMENTATIVE EXPLANATION" in text
    assert "CAUSAL EXPLANATION" in text
    assert "not interchangeable" in text.lower()


def test_panel_classes_are_importable():
    pytest.importorskip("textual")

    from tui.app.aspic_causal_panels import (
        AspicGraphPanel,
        CausalModelPanel,
        ExplanationPanel,
    )

    for cls in (AspicGraphPanel, CausalModelPanel, ExplanationPanel):
        assert isinstance(cls, type)


def test_tui_headless_smoke_new_panels():
    import asyncio

    pytest.importorskip("textual")

    from tui.app import JiminyTUI

    async def run():
        app = JiminyTUI(scenario_path="scenarios/agrobot.yaml")
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.press("a")
            await pilot.press("c")
            await pilot.press("x")
            assert (
                app.query_one("#aspic_panel").__class__.__name__
                == "AspicGraphPanel"
            )
            assert (
                app.query_one("#causal_panel").__class__.__name__
                == "CausalModelPanel"
            )
            assert (
                app.query_one("#explanation_panel").__class__.__name__
                == "ExplanationPanel"
            )

    asyncio.run(run())
