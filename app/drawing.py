from html import escape


def _dim(x1, y1, x2, y2, label, offset=18):
    """SVG dimension line with arrows and a readable label."""
    if y1 == y2:
        y = y1 + offset
        return (f'<line class="dim" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" />'
                f'<line class="ext" x1="{x1}" y1="{y1}" x2="{x1}" y2="{y+5}" />'
                f'<line class="ext" x1="{x2}" y1="{y2}" x2="{x2}" y2="{y+5}" />'
                f'<text class="dim-label" x="{(x1+x2)/2}" y="{y-6}" text-anchor="middle">{escape(label)}</text>')
    x = x1 + offset
    return (f'<line class="dim" x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" />'
            f'<line class="ext" x1="{x1}" y1="{y1}" x2="{x+5}" y2="{y1}" />'
            f'<line class="ext" x1="{x2}" y1="{y2}" x2="{x+5}" y2="{y2}" />'
            f'<text class="dim-label" x="{x+8}" y="{(y1+y2)/2}" transform="rotate(90 {x+8} {(y1+y2)/2})" text-anchor="middle">{escape(label)}</text>')


def generate_svg(params):
    """Generate schematic front elevation and plan views, scaled from inputs.

    Geometry policy: span and lifting height are input-driven. Girder depth,
    end-carriage proportions and trolley size are illustrative fixed proportions,
    not engineering design equations or manufacturer dimensions.
    """
    span = float(params["span_m"])
    lift = float(params["lifting_height_m"])
    capacity = float(params["capacity_t"])
    approach = float(params.get("end_approach_m", 0.235))
    # Fit drawing into a fixed viewBox while retaining a common scale per view.
    sx = min(620 / span, 24)
    sy = min(250 / lift, 24)
    left, right = 100, 100 + span * sx
    rail_y, hook_y = 190, 190 + lift * sy
    girder_h = max(12, min(28, span * 0.8))  # visual estimate only
    trolley_w = max(36, min(70, span * 2.0))
    trolley_x = (left + right - trolley_w) / 2
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 760" role="img" aria-labelledby="title desc">
<title id="title">Conceptual overhead crane drawing</title>
<desc id="desc">Front elevation and plan view with input dimensions in millimetres.</desc>
<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="3.5" refY="3.5" orient="auto-start-reverse"><path d="M0,0 L7,3.5 L0,7 z" fill="#b45309"/></marker></defs>
<style>
.frame{{fill:none;stroke:#64748b;stroke-width:2}} .crane{{fill:#dbeafe;stroke:#1e3a8a;stroke-width:3}}
.detail{{fill:#f8fafc;stroke:#334155;stroke-width:2}} .dim{{stroke:#b45309;stroke-width:1.5;marker-start:url(#arrow);marker-end:url(#arrow)}}
.ext{{stroke:#b45309;stroke-width:1}} .dim-label{{font:13px Arial,sans-serif;fill:#92400e}}
.heading{{font:bold 19px Arial;fill:#0f172a}} .note{{font:12px Arial;fill:#475569}} .main-label{{font:14px Arial;fill:#0f172a}}
</style>
<text class="heading" x="45" y="35">FRONT ELEVATION</text>
<text class="note" x="45" y="55">Conceptual arrangement — not for fabrication or structural approval</text>
''']
    # runway supports and bridge girder
    svg.append(f'<line class="frame" x1="{left-25}" y1="{rail_y-35}" x2="{right+25}" y2="{rail_y-35}"/><line class="frame" x1="{left-25}" y1="{rail_y-28}" x2="{right+25}" y2="{rail_y-28}"/>')
    svg.append(f'<rect class="crane" x="{left}" y="{rail_y}" width="{span*sx}" height="{girder_h}" rx="3"/>')
    svg.append(f'<rect class="detail" x="{left-16}" y="{rail_y-5}" width="16" height="{girder_h+16}"/><rect class="detail" x="{right}" y="{rail_y-5}" width="16" height="{girder_h+16}"/>')
    svg.append(f'<rect class="detail" x="{trolley_x}" y="{rail_y-22}" width="{trolley_w}" height="20" rx="4"/>')
    hook_start = rail_y + girder_h + 2
    svg.append(f'<line class="frame" x1="{(left+right)/2}" y1="{hook_start}" x2="{(left+right)/2}" y2="{hook_y-10}"/><path class="detail" d="M{(left+right)/2-8},{hook_y-10} q-5,15 8,17 q13,-2 8,-17"/>')
    svg.append(f'<line class="frame" x1="45" y1="{hook_y}" x2="{right+55}" y2="{hook_y}"/><text class="main-label" x="{right+60}" y="{hook_y+4}">FLOOR</text>')
    svg.append(_dim(left, rail_y-40, right, rail_y-40, f"Span: {span*1000:.0f} mm", -18))
    svg.append(_dim(right+28, rail_y, right+28, hook_y, f"Lifting height: {lift*1000:.0f} mm", 24))
    svg.append(f'<text class="main-label" x="{trolley_x+trolley_w/2}" y="{rail_y-29}" text-anchor="middle">Trolley / hoist</text>')
    svg.append(f'<text class="note" x="{left}" y="{rail_y+girder_h+35}">Rated capacity: {capacity:g} t</text>')
    svg.append(f'<text class="note" x="{left}" y="{rail_y+girder_h+53}">End approach input: {approach*1000:.0f} mm (schematic annotation)</text>')
    # plan view, with length dimension represented by span and simplified end carriages
    py = 540
    plan_h = 70
    svg.append('<text class="heading" x="45" y="440">TOP / PLAN VIEW</text>')
    svg.append(f'<rect class="crane" x="{left}" y="{py}" width="{span*sx}" height="{plan_h}" rx="3"/>')
    svg.append(f'<rect class="detail" x="{left-16}" y="{py-7}" width="16" height="{plan_h+14}"/><rect class="detail" x="{right}" y="{py-7}" width="16" height="{plan_h+14}"/>')
    svg.append(f'<rect class="detail" x="{trolley_x}" y="{py+10}" width="{trolley_w}" height="{plan_h-20}" rx="4"/>')
    svg.append(f'<line class="frame" x1="{left-30}" y1="{py-20}" x2="{right+30}" y2="{py-20}"/><line class="frame" x1="{left-30}" y1="{py+plan_h+20}" x2="{right+30}" y2="{py+plan_h+20}"/>')
    svg.append(_dim(left, py+plan_h+25, right, py+plan_h+25, f"Bridge span: {span*1000:.0f} mm", 28))
    svg.append(f'<text class="note" x="45" y="690">Dimensions shown are derived from user inputs. Proportions of unparameterized components are illustrative estimates.</text>')
    svg.append('</svg>')
    return ''.join(svg)
