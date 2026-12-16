"""Layout and import compatibility for the consolidated CLI packages."""

from __future__ import annotations


def test_cli_shims_reexport_real_modules():
    import cli.main as root_main
    import jiminy.interfaces.cli.main as real_main

    assert root_main.main is real_main.main
    assert root_main.build_parser is real_main.build_parser
    assert root_main.EXIT_OK == real_main.EXIT_OK == 0
    assert root_main.EXIT_ERROR == real_main.EXIT_ERROR == 1
    assert root_main.EXIT_USAGE == real_main.EXIT_USAGE == 2
    assert root_main.EXIT_BACKEND == real_main.EXIT_BACKEND == 3
    assert root_main.VIEWS == real_main.VIEWS


def test_legacy_cli_shims_reexport_real_modules():
    import cli.aspic_cli as root_aspic
    import cli.causal_cli as root_causal
    import cli.jiminy_cli as root_legacy
    import jiminy.interfaces.cli.aspic_cli as real_aspic
    import jiminy.interfaces.cli.causal_cli as real_causal
    import jiminy.interfaces.cli.jiminy_cli as real_legacy

    assert root_aspic.main is real_aspic.main
    assert root_causal.main is real_causal.main
    assert root_legacy.main is real_legacy.main
    assert callable(root_aspic.main)
    assert callable(root_causal.main)
    assert callable(root_legacy.main)
