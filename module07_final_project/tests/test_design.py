import xml.etree.ElementTree as ET

import design


def test_artwork_is_valid_svg_with_many_fine_lines():
    root = ET.fromstring(design.art_svg())
    paths = [el for el in root.iter() if el.tag.endswith("path")]
    assert len(paths) == design.LINE_COUNT
    assert root.attrib["aria-label"]


def test_lines_never_cross_each_other():
    top = design.line_points(0)
    for index in range(1, design.LINE_COUNT):
        lower = design.line_points(index)
        for (_, y_top), (_, y_low) in zip(top, lower):
            assert y_low > y_top
        top = lower


def test_design_has_no_scripts_and_names_all_four_stages():
    markup = design.hero_html() + design.STYLE
    assert "<script" not in markup.lower()
    for stage in design.STAGES:
        assert stage in markup
