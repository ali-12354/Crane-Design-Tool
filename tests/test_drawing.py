from app.drawing import generate_svg


def test_svg_contains_views_and_dimensions(valid_payload):
    svg=generate_svg(valid_payload)
    assert '<svg' in svg and '</svg>' in svg
    assert 'FRONT ELEVATION' in svg and 'TOP / PLAN VIEW' in svg
    assert '25000 mm' in svg and '7900 mm' in svg

def test_svg_escapes_user_text(valid_payload):
    valid_payload['name']='<script>alert(1)</script>'
    svg=generate_svg(valid_payload)
    assert '<script>' not in svg

def test_svg_changes_when_dimensions_change(valid_payload):
    first=generate_svg(valid_payload)
    valid_payload['span_m']=18
    second=generate_svg(valid_payload)
    assert first != second and '18000 mm' in second

def test_svg_is_valid_xml(valid_payload):
    import xml.etree.ElementTree as ET
    ET.fromstring(generate_svg(valid_payload))
