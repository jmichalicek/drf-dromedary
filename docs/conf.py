# Configuration file for the Sphinx documentation builder.
#
# This file only contains a selection of the most common options. For a full
# list see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

from django.conf import settings

# -- Path setup --------------------------------------------------------------

here = Path(__file__).parent.resolve()
sys.path.insert(0, str(here / ".." / "src"))

# -- Django setup -------------------------------------------------------------

if not settings.configured:
    settings.configure(
        SECRET_KEY="docs",
        INSTALLED_APPS=[],
        REST_FRAMEWORK={},
    )

# -- Project information -----------------------------------------------------

with (here / ".." / "pyproject.toml").open("rb") as fp:
    pyproject_toml_data = tomllib.load(fp)

project = pyproject_toml_data["project"]["name"]
copyright = "2026 Justin Michalicek"
author = "Justin Michalicek"

# The version info for the project you're documenting, acts as replacement
# for |version| and |release|, also used in various other places throughout
# the built documents.

version = pyproject_toml_data["project"]["version"]
release = version

# -- General configuration ---------------------------------------------------

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "myst_parser",
]

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
exclude_patterns = [
    ".venv",
    "_build",
]

autodoc_typehints = "description"

# -- Options for HTML output -------------------------------------------------

# The theme to use for HTML and HTML Help pages.  See the documentation for
# a list of builtin themes.
#
# html_logo = "_static/logo.svg"
html_theme = "furo"
html_theme_options = {
    "dark_css_variables": {
        "admonition-font-size": "100%",
        "admonition-title-font-size": "100%",
    },
    "light_css_variables": {
        "admonition-font-size": "100%",
        "admonition-title-font-size": "100%",
    },
    "source_repository": "https://github.com/jmichalicek/drf-dromedary/",
    "source_branch": "main",
    "source_directory": "docs/",
}

# -- Options for LaTeX output ------------------------------------------

# Grouping the document tree into LaTeX files. List of tuples
# (source start file, target name, title, author, documentclass [howto/manual]).
latex_documents = [
    (
        "index",
        "drf-dromedary.tex",
        "drf-dromedary Documentation",
        "Justin Michalicek",
        "manual",
    ),
]

# -- Options for Intersphinx -------------------------------------------

intersphinx_mapping = {
    "django": (
        "https://docs.djangoproject.com/en/stable/",
        "https://docs.djangoproject.com/en/stable/_objects/",
    ),
}

# Handle github admonitions borrowed from https://github.com/python-project-templates/yardang/blob/b87fed488ac95ac99997d53fcb6cf1807b5f4ab4/yardang/conf.py.j2#L156
# and discussions at https://github.com/executablebooks/MyST-Parser/issues/845
_GITHUB_ADMONITIONS = {
    "> [!NOTE]": "note",
    "> [!TIP]": "tip",
    "> [!IMPORTANT]": "important",
    "> [!WARNING]": "warning",
    "> [!CAUTION]": "caution",
}

import logging

print("DOES THIS OUTPUT?")

logger = logging.getLogger(__name__)
def run_convert_github_admonitions_to_rst(app, relative_path, parent_docname, lines):
    # def run_convert_github_admonitions_to_rst(app, filename, lines):
    print("IN include read hoook!")
    # loop through lines, replace github admonitions
    for i, orig_line in enumerate(lines):
        orig_line_splits = orig_line.split("\n")
        replacing = False
        for j, line in enumerate(orig_line_splits):
            # look for admonition key
            for admonition_key, myst_admonition_value in _GITHUB_ADMONITIONS.items():
                print(f"admonition_key in line??{admonition_key in line}")
                print(line)
                if admonition_key in line:
                    line = line.replace(admonition_key, ":::{" + myst_admonition_value + "}\n")
                    # start replacing quotes in subsequent lines
                    replacing = True
                    break
            else:
                # replace indent to match directive
                if replacing and "> " in line:
                    line = line.replace("> ", "  ")
                elif replacing:
                    # missing "> ", so stop replacing and terminate directive
                    line = f"\n:::\n{line}"
                    replacing = False
            # swap line back in splits
            orig_line_splits[j] = line
        # swap line back in original
        lines[i] = "\n".join(orig_line_splits)

def setup(app):
    print("IN SETUP")
    app.connect("include-read", run_convert_github_admonitions_to_rst)
    # app.connect("source-read", run_convert_github_admonitions_to_rst)