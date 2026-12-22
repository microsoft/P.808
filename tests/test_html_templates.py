"""
/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/
"""

import importlib
import re
from pathlib import Path

import pytest


TEMPLATES = Path(__file__).parents[1] / "src" / "P808Template"


@pytest.fixture
def preview_html(monkeypatch):
    """
    Import the preview utility using the same module path as master_script.

    :param monkeypatch: Fixture for temporarily adding the source directory.
    :return: The preview module.
    """
    monkeypatch.syspath_prepend(str(TEMPLATES.parent))
    return importlib.import_module("utils.preview_html")


@pytest.mark.parametrize("path", sorted(TEMPLATES.glob("*.html")), ids=lambda path: path.name)
def test_hitapp_and_preview_assets(path, preview_html):
    """
    Check that HITs and standalone previews both load jQuery before Bootstrap.

    :param path: HIT template, including the standalone qualification task.
    :param preview_html: Preview module.
    :return: None.
    """
    html = path.read_text(encoding="utf-8")
    scripts = r"""<script\b[^>]*\ssrc=["']([^"']+)["']"""
    assert re.findall(scripts, html) == ["../assets/jquery.min.js", "../assets/bootstrap.min.js"]
    assert 'href="../assets/bootstrap.min.css"' in html

    cdn = preview_html.PUBLIC_CDN_MAP
    preview = preview_html.replace_with_public_urls(html)
    assert re.findall(scripts, preview) == [cdn["jquery.min.js"], cdn["bootstrap.min.js"]]
    assert f'href="{cdn["bootstrap.min.css"]}"' in preview
    assert preview_html.replace_with_public_urls(preview) == preview


@pytest.mark.parametrize("base", ["https://p910.planetstat.net/api/static/assets", "../assets"])
def test_preview_preserves_existing_jquery_and_unrelated_urls(base, preview_html):
    """
    Convert existing imports only once without rewriting other hosts' assets.

    :param base: Legacy or relative asset path.
    :param preview_html: Preview module.
    :return: None.
    """
    other = '<script src="https://example.org/../assets/bootstrap.min.js"></script>'
    html = (
        f'<script src="{base}/jquery.min.js"></script>'
        f'<script src="{base}/bootstrap.min.js"></script>'
        + other
    )
    cdn = preview_html.PUBLIC_CDN_MAP
    preview = preview_html.replace_with_public_urls(html)
    assert preview.count("jquery.min.js") == 1
    assert preview.index(cdn["jquery.min.js"]) < preview.index(cdn["bootstrap.min.js"])
    assert other in preview


def test_p835_unanswered_questions_link_closes_before_paragraph():
    """
    Verify that the P.835 unanswered-questions link has a closing anchor tag.

    :return: None.
    """
    template_path = TEMPLATES / "P835_template_one_audio.html"
    template = template_path.read_text(encoding="utf-8")
    link_start = template.index('<a id="myLink"')
    link_end = template.index("</a>", link_start)
    paragraph_end = template.index("</p>", link_start)

    assert link_end < paragraph_end
