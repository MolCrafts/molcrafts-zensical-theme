"""Every molpy compute figure still embeds the authored Vega-Lite data."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from molcrafts_zensical_theme.formatters import molplot_fence

DOCS = Path(__file__).resolve().parents[2] / "molpy" / "docs"
FENCE = re.compile(r"```molplot([^\n]*)\n(.*?)```", re.DOTALL)


def _options(header: str) -> dict[str, str]:
    return dict(re.findall(r'([\w-]+)="([^"]*)"', header))


@pytest.fixture(scope="module")
def figures() -> list[tuple[Path, str]]:
    if not DOCS.is_dir():
        pytest.skip("molpy docs are not beside this theme")
    found: list[tuple[Path, str]] = []
    for path in sorted(DOCS.rglob("*.md")):
        for match in FENCE.finditer(path.read_text(encoding="utf-8")):
            html = molplot_fence(
                match.group(2),
                "molplot",
                "molplot",
                {**_options(match.group(1)), "root": str(DOCS)},
                None,
            )
            found.append((path, html))
    return found


EXPECTED = {
    "cluster.md",
    "decomposition.md",
    "density.md",
    "dielectric.md",
    "diffraction.md",
    "distribution.md",
    "environment.md",
    "msd.md",
    "neighborlist.md",
    "order.md",
    "persist.md",
    "rdf.md",
    "reorientation.md",
    "shape.md",
    "spectra.md",
    "vacf.md",
    "van_hove.md",
    "voronoi.md",
}


def test_every_molpy_figure_uses_the_chart_element(figures: list[tuple[Path, str]]) -> None:
    assert {path.name for path, _html in figures} == EXPECTED
    assert len(figures) == 20
    for path, html in figures:
        assert "molplot-error" not in html, path
        assert "<molcrafts-chart" in html, path
        assert "<molplot-chart" not in html, path
        assert 'preset="molplot"' in html, path
        assert 'theme="auto"' in html, path
        assert 'aspect="16:10"' in html, path
        assert "Times New Roman" in html, path
        assert "$file" not in html, path


def test_argon_rdf_keeps_the_published_scale(figures: list[tuple[Path, str]]) -> None:
    html = next(html for path, html in figures if path.name == "rdf.md" and "g(r)" in html)
    payload = html.split('<script type="application/json">', 1)[1].split("</script>", 1)[0]
    spec = json.loads(payload)
    assert spec["mark"]["strokeWidth"] == 2.4
    assert spec["encoding"]["x"]["scale"]["domain"] == [0, 14]
    assert spec["encoding"]["y"]["scale"]["domain"] == [0, 3.2]
    assert spec["encoding"]["x"]["title"] == "r (Å)"
    values = spec["data"]["values"]
    source = DOCS / "series/rdf/argon_gr.json"
    assert values == json.loads(source.read_text(encoding="utf-8"))
    assert values[0]["g"] == 0.0
