from __future__ import annotations

from importlib.metadata import entry_points
from pathlib import Path

from jinja2 import Environment


def _theme_dir() -> Path:
    """Resolve the theme directory the way Zensical's `get_theme_dir` does."""
    theme = next(
        ep for ep in entry_points(group="mkdocs.themes") if ep.name == "molcrafts"
    )
    return Path(str(theme.load().__file__)).parent


def test_theme_directory_ships_the_theme_files() -> None:
    theme_dir = _theme_dir()

    assert (theme_dir / "mkdocs_theme.yml").is_file()
    assert (theme_dir / "main.html").is_file()
    assert (theme_dir / "partials" / "copyright.html").is_file()
    assert (theme_dir / "assets" / "stylesheets" / "molcrafts.css").is_file()


def test_embeds_guard_reports_unregistered_molplot_in_console() -> None:
    """A 404'd elements.js must not stay silent — guard names the tag and hint."""
    root = Path(__file__).resolve().parents[1]
    templates = root / "src" / "molcrafts_zensical_theme" / "templates"
    guard = (templates / "assets" / "javascripts" / "embeds-guard.js").read_text(
        encoding="utf-8"
    )
    main = (templates / "main.html").read_text(encoding="utf-8")
    assert "customElements.get('molplot-chart')" in guard
    assert "customElements.get('molcrafts-chart')" in guard
    assert "console.error" in guard
    assert "assets/molplot/elements.js" in guard
    assert "assets/molcrafts-chart/browser.js" in guard
    assert "enable_molplot" in guard
    assert "whenDefined" in guard
    assert "embeds-guard.js" in main


def test_embeds_guard_names_the_flag_for_an_undefined_chart_element() -> None:
    """The theme loads the chart bundle, so the hint names its flag, not a script tag."""
    root = Path(__file__).resolve().parents[1]
    guard = (
        root
        / "src"
        / "molcrafts_zensical_theme"
        / "templates"
        / "assets"
        / "javascripts"
        / "embeds-guard.js"
    ).read_text(encoding="utf-8")
    report_chart = guard[
        guard.index("function reportChart") : guard.index("function reportMolvis")
    ]

    assert "enable_molplot" in report_chart


def _render_chart_loader(extra: dict) -> str:
    """Render what `main.html` puts in the scripts block ahead of the base scripts."""
    root = Path(__file__).resolve().parents[1]
    main = (
        root / "src" / "molcrafts_zensical_theme" / "templates" / "main.html"
    ).read_text(encoding="utf-8")
    start = main.index("{% block scripts %}") + len("{% block scripts %}")
    env = Environment(autoescape=True)
    env.filters["url"] = lambda value: f"../{value}"
    return env.from_string(main[start : main.index("{{ super() }}", start)]).render(
        config={"extra": extra}
    )


def test_enable_flag_loads_the_bundle_of_each_chart_element() -> None:
    """Products only flip extra.molcrafts.enable_molplot; the theme owns the URLs.

    A `molplot` fence emits `<molcrafts-chart>` and a hand-written page may hold
    `<molplot-chart>`: each bundle is tried at its staged path, then on the CDN.
    """
    loader = _render_chart_loader({"molcrafts": {"enable_molplot": True}})

    assert "../assets/molcrafts-chart/browser.js" in loader
    assert (
        "https://cdn.jsdelivr.net/npm/@molcrafts/ui-vega-lite@0.1.0-alpha.1"
        "/dist/browser/browser.js"
    ) in loader
    assert "../assets/molplot/elements.js" in loader
    assert "https://cdn.jsdelivr.net/npm/@molcrafts/molplot@" in loader


def test_no_chart_bundle_is_loaded_without_the_flag() -> None:
    for extra in ({}, {"molcrafts": {"product": "molpy"}}):
        loader = _render_chart_loader(extra)

        assert "import(" not in loader
        assert "jsdelivr" not in loader


def test_theme_directory_ships_no_package_code() -> None:
    """Zensical copies every non-template file from the theme directory into the
    built site, so package modules must live outside it — only the `__init__.py`
    that makes the directory importable may stay."""
    modules = sorted(path.name for path in _theme_dir().glob("*.py"))

    assert modules == ["__init__.py"]


def test_formatters_live_outside_the_theme_directory() -> None:
    from molcrafts_zensical_theme import formatters

    assert Path(str(formatters.__file__)).parent != _theme_dir()
