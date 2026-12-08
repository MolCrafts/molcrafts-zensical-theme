# MolCrafts Zensical Theme

[![CI](https://img.shields.io/github/actions/workflow/status/MolCrafts/molcrafts-zensical-theme/test.yml?label=CI)](https://github.com/MolCrafts/molcrafts-zensical-theme/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/molcrafts-zensical-theme?label=PyPI)](https://pypi.org/project/molcrafts-zensical-theme/)
[![License](https://img.shields.io/badge/license-BSD--3--Clause-blue)](LICENSE)

The MolCrafts Zensical Theme is the documentation theme shared by the manuals
of the MolCrafts projects. It extends the `modern` variant of
[Zensical](https://zensical.org/) with the MolCrafts palette and typography, a
manual-style home page, figure cards, and Markdown fences that embed MolVis
molecular viewers and Vega-Lite charts. The same distribution carries a C++
handler for mkdocstrings. The theme consists of Jinja templates, static CSS
and JavaScript and one Python module of fence formatters; it is distributed as
a Python package and enabled with one line of a site's `zensical.toml`.

Each MolCrafts project keeps its manual in its own repository. Left to
themselves, the sites would each carry a copy of the palette, the home-page
layout, the figure markup and the scripts that guard embedded viewers, and the
copies would drift apart. The theme is built to be the single owner of that
visual system: a site names the theme, declares at most its product accent
colour, and writes content. A layout that a second project needs becomes a
component or modifier of the theme instead of a rule copied into two site
stylesheets, and the fences are implemented here so that building a manual
needs this package and Zensical and no other MolCrafts Python package.

The theme is in alpha, at version 0.3.0, and follows Zensical, which has not
reached 1.0.

## Installing MolCrafts Zensical Theme

The theme is published on PyPI as `molcrafts-zensical-theme` and requires
Python 3.12 or later. It installs Zensical ≥ 0.0.45, mkdocstrings ≥ 1.0.0 and
PyYAML ≥ 6.0.

```bash
pip install molcrafts-zensical-theme
```

A site enables it in `zensical.toml`:

```toml
[project.theme]
name = "molcrafts"

[project.extra.molcrafts]
product = "molpy"
accent = "#0284c7"
```

The `[project.theme]` table is the whole visual setup. The theme supplies the
palette, fonts and navigation features, so a site does not list `features` or
`palette` of its own. The `[project.extra.molcrafts]` table is optional; a
site without it uses the default forest and sand accent.

The C++ handler additionally needs the `doxygen` executable on `PATH`. The
browser bundles that draw the embedded viewers and charts are not part of the
theme; see [Capabilities](#capabilities).

## Building from source

```bash
git clone https://github.com/MolCrafts/molcrafts-zensical-theme.git
cd molcrafts-zensical-theme
uv run --extra dev tox -e py
uv run zensical build -f examples/zensical.toml
```

The tox environment builds the wheel and runs the test suite against the
installed wheel, so the package data is tested as shipped. The second command
builds the example site under `examples/` into `examples/site`;
`zensical serve` with the same option serves it with live reload. The C++ page
of the example needs Doxygen.

## Example

The fences are registered once in `zensical.toml`. The site also loads the
viewer bundle that defines the custom element, and turns on `enable_molplot`
so that the theme loads the chart element:

```toml
[project]
extra_javascript = [
  { path = "https://cdn.jsdelivr.net/npm/@molcrafts/molvis-stage-viewer@0.3.0/dist/main.js", type = "module" },
]

[project.extra.molcrafts]
enable_molplot = true

[project.markdown_extensions.pymdownx.superfences]
custom_fences = [
  { name = "molvis", class = "molvis", format = "molcrafts_zensical_theme.formatters.molvis_fence" },
  { name = "molvis-gallery", class = "molvis-gallery", format = "molcrafts_zensical_theme.formatters.molvis_gallery_fence" },
  { name = "molplot", class = "molplot", format = "molcrafts_zensical_theme.formatters.molplot_fence", validator = "molcrafts_zensical_theme.formatters.molplot_validator" },
]
```

Declaring `markdown_extensions` replaces the default set of Zensical, so a
real configuration also lists the standard extensions, `attr_list` among
them; [`examples/zensical.toml`](examples/zensical.toml) is complete.

A page then states its hero in the front matter and embeds a structure and a
chart as fenced blocks. The body of a `molvis` fence is the structure file and
the body of a `molplot` fence is a Vega-Lite specification in YAML or JSON:

````markdown
---
title: molpack
hide: [navigation, toc]
hero:
  kicker: Manual
  description: Packing of molecules into simulation boxes.
  actions:
    - { label: Get started, href: getting_started/, style: primary }
  install:
    command: pip install molpack
---

```{.molvis format="xyz" representation="ball-and-stick" controls="view"}
3
water
O  0.0000  0.0000  0.0000
H  0.9572  0.0000  0.0000
H -0.2390  0.9266  0.0000
```

```molplot preset="molplot" aspect="16:10" interactive="false"
mark: line
data:
  values:
    - {r: 3.4, g: 0.2}
    - {r: 3.7, g: 2.9}
encoding:
  x: {field: r, type: quantitative, title: "r (Å)"}
  y: {field: g, type: quantitative, title: "g(r)"}
```
````

The first fence becomes a `<molvis-viewer>` element and the second a
`<molcrafts-chart>` element that carries the specification as JSON.

## Capabilities

- Site appearance
  - Base: the Zensical `modern` variant, Inter for text, JetBrains Mono for
    code, Lucide icons, and the MolCrafts mark as logo and favicon
  - Colour: a light and a dark palette that follow the system preference,
    with a toggle; brand anchors as CSS custom properties in `tokens.css`
  - Navigation: sticky tabs, sections, section index pages, breadcrumbs,
    instant navigation with prefetch, anchor tracking, back-to-top and footer
    links
  - Content: copy, select and annotate controls on code blocks, linked
    content tabs, footnote tooltips, search highlighting and suggestions, and
    a table of contents that follows the scroll position
  - Footer: a credit line for Zensical and the theme, removed by
    `extra.generator = false`
- Site configuration, in `[project.extra.molcrafts]`
  - `product`: sets `data-molcrafts-product` on the root element, so that a
    stylesheet can address one product
  - `accent`: the product accent of links, hovers and focus rings
  - `accent_soft`: the translucent companion of the accent; derived from
    `accent` when absent
  - `enable_molplot`: loads the scripts of both chart elements, each from the
    site's `assets/` when present and else from the jsDelivr CDN: the
    `<molcrafts-chart>` that the `molplot` fence emits, from
    `assets/molcrafts-chart/browser.js` or `@molcrafts/ui-vega-lite@0.1.0-alpha.1`,
    and the earlier `<molplot-chart>` of hand-written pages, from
    `assets/molplot/elements.js` or `@molcrafts/molplot@latest`
- Home page
  - Front-matter key `hero`: `kicker`, `title` (the site name when absent),
    `description`, `actions` (`label`, `href`, `style`), `install` (one
    `command`, or `methods` shown as tabs, each with a copy button) and
    `badges` (`img`, `href`, `alt`)
  - Container: `molcrafts-manual-home`
  - Sections: `molcrafts-manual-section` with
    `molcrafts-manual-section__header` and `molcrafts-manual-eyebrow`, and
    the frames `--compact`, `--stack`, `--flip` and `--body-col`
  - Content templates: `molcrafts-manual-grid` (`--cols-2`, `--cols-3`),
    `molcrafts-manual-list`, `molcrafts-manual-index`,
    `molcrafts-workflow-list`, `molcrafts-feature-matrix` (`--cards`),
    `molcrafts-doc-map` (`--cards`), `molcrafts-tile-grid` (`--cols-2`) and
    `molcrafts-link-list`
  - `molcrafts-sr-only`: a visually hidden heading
- Figures
  - `molcrafts-figure`: a framed card with the viewer or chart in
    `molcrafts-figure__body` (`--chart` for charts) and a caption below,
    labelled with `molcrafts-figure__label`
  - `molcrafts-figure-grid`: two figures side by side
- Markdown fences, in `molcrafts_zensical_theme.formatters`
  - `molvis`: emits `<molvis-viewer>` from an inline structure. Attributes:
    `format` (required), `representation`, `controls`, `modes`, `mode`,
    `background`, `width`, `height`
  - `molvis-gallery`: emits `<molvis-style-gallery>` from an inline structure
    or `src`. Attributes: `format`, `representations`, `background`,
    `rotation-speed`
  - MolVis formats: `pdb`, `xyz`, `cif`, `sdf`, `mol2`, `gro`, `lammps`,
    `lammps-dump`, `poscar`, `cube`, `chgcar`, `dcd`, `xtc`, `trr`
  - `molplot`: emits `<molcrafts-chart>` from a Vega-Lite specification.
    The header options `preset`, `aspect` (16:10 when absent),
    `interactive`, `theme` and `width` become attributes of the element, and
    `root` sets the directory against which data files are resolved. `theme`
    and `width` are read by the pinned `0.1.0-alpha.1` element; `width` sets
    the chart width outside a figure card (default `min(100%, 36rem)`)
  - `molplot` data references: `{$file: path}` embeds a JSON, YAML or CSV
    file from the documentation root as inline values, `$as: url` keeps it as
    a site URL, and `{$url: ...}` names a remote source
  - `molplot` typography: serif and mathematical fonts for axes, legends and
    titles, merged under the `config` of the specification
  - Validation: a `molvis` or `molvis-gallery` fence with an unknown
    attribute, format, control, mode or representation is not converted and
    stays in the page as plain text; a `molplot` body that cannot be parsed
    or resolved is replaced by a `molplot-error` message
  - Bundle staging: when a build of `@molcrafts/molvis-stage-viewer`,
    `@molcrafts/molvis-sketch-viewer` or `@molcrafts/ui-vega-lite` is found in
    `node_modules` or in a sibling checkout, it is copied to `docs/assets/`
  - Embed guard: `embeds-guard.js` marks a `<molvis-viewer>`,
    `<molcrafts-chart>` or `<molplot-chart>` whose element was never defined
    and reports the missing script in the console
- Mathematics
  - MathJax configuration for `pymdownx.arithmatex` with `generic = true`;
    the site loads the MathJax library itself
  - Re-typesetting after each instant-navigation page change
- C++ API reference
  - mkdocstrings handler `cpp`, which runs Doxygen and renders its XML
  - Declarations: namespaces, classes, structs, unions, concepts, enums,
    type aliases, variables, functions and overload sets
  - Handler keys: `input`, `file_patterns`, `build_dir`, `doxygen_bin`,
    `doxygen_timeout`, `recursive`, `extra_doxygen`
  - Render options: `heading_level`, `show_root_heading`,
    `show_root_full_path`, `members`, `members_order`, `show_private`,
    `show_protected`, `show_source_location`, `separate_signature`,
    `show_template_parameters`, `show_enum_values`

The `molvis` and `molvis-gallery` fences take their attributes in the
attribute-list form, as in the example, which needs the `attr_list`
extension. The `molplot` fence takes its options directly after the fence
name, and a header with an unknown option is not treated as a fence.

The element drawn by the `molplot` fence is defined by the browser bundle of
`@molcrafts/ui-vega-lite`, from
[molcrafts-ui](https://github.com/MolCrafts/molcrafts-ui). A site turns on
`enable_molplot` and lists no chart script itself: the theme imports
`assets/molcrafts-chart/browser.js`, which the formatter copies into
`docs/assets/molcrafts-chart/` when it finds a build, and falls back to
`@molcrafts/ui-vega-lite@0.1.0-alpha.1` on jsDelivr.

The rule recorded in this repository as "Product `extra.css` — iron law" is
that product documentation must not re-skin the theme. A site stylesheet holds
only markup that is unique to that product; the palette, the hero, the
home-page components and the figures are styled here and nowhere else.

## Documentation

- [`examples/zensical.toml`](examples/zensical.toml): A complete site
  configuration with the fences, MathJax and the C++ handler
- [`examples/docs/index.md`](examples/docs/index.md): A home page built from
  the hero and the manual-home components
- [`examples/docs/components.md`](examples/docs/components.md): A catalogue
  page of the components and of the standard Zensical elements under the theme
- [`examples/docs/molvis.md`](examples/docs/molvis.md) and
  [`examples/docs/molplot.md`](examples/docs/molplot.md): The embedded viewer
  and chart, with their attributes and figure cards
- [`examples/docs/cpp.md`](examples/docs/cpp.md): The C++ handler applied to
  [`examples/cpp/include/demo/api.hpp`](examples/cpp/include/demo/api.hpp)
- [Zensical](https://zensical.org/): The documentation engine and its
  authoring features
- [Issue tracker](https://github.com/MolCrafts/molcrafts-zensical-theme/issues)

## Directory organization

- [`src/molcrafts_zensical_theme`](src/molcrafts_zensical_theme): The Python
  package; `formatters.py` holds the fence formatters
- [`src/molcrafts_zensical_theme/templates`](src/molcrafts_zensical_theme/templates):
  The theme directory that Zensical loads: `mkdocs_theme.yml`, `main.html`,
  `partials/` and `assets/`
- [`src/mkdocstrings_handlers/cpp`](src/mkdocstrings_handlers/cpp): The C++
  handler for mkdocstrings and its template
- [`examples`](examples): The example site and the C++ header it documents
- [`tests`](tests): Tests of the formatters, the handler, the package layout
  and the brand tokens

Zensical finds the theme through the `mkdocs.themes` entry point and copies
every non-template file of the theme directory into the built site, which is
why package code is kept outside `templates/`.

## Contributing

Changes are submitted as pull requests against the `dev` branch. The checks
are the hooks in `.pre-commit-config.yaml` and
`uv run --extra dev tox -e py`. The theme stays Jinja templates and static
assets, and `tokens.css` is kept identical to the brand tokens of the
MolCrafts index site. A release is a `v*` tag that matches the version in
`pyproject.toml`.

## License

The MolCrafts Zensical Theme is distributed under the
[BSD 3-Clause License](LICENSE).
