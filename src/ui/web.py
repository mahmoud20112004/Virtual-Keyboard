import html

COLORS = {"normal": "#262b3a", "special": "#1f2330", "hover": "#5b8cff",
          "pressed": "#35c47c", "disabled": "#1b1e28"}
WIDTH, HEIGHT = 1000, 320


def keyboard_html(keys, hover_keys=(), cursors=(), pressed=None, pinched=False, active=True):
    parts = [f'<div style="position:relative;width:100%;aspect-ratio:{WIDTH}/{HEIGHT};'
             'container-type:inline-size;direction:ltr">']
    for key in keys:
        state = ("disabled" if not active else "pressed" if key == pressed else
                 "hover" if key in hover_keys else
                 "normal" if key.kind == "char" else "special")
        size = 2.6 if key.kind == "char" else 1.7
        parts.append(
            f'<div data-state="{state}" style="position:absolute;left:{key.x / WIDTH:.3%};'
            f'top:{key.y / HEIGHT:.3%};width:{key.width / WIDTH:.3%};'
            f'height:{key.height / HEIGHT:.3%};background:{COLORS[state]};border-radius:10px;'
            'display:flex;align-items:center;justify-content:center;color:#e8eaf0;'
            f'font-weight:700;font-size:{size}cqw">{html.escape(key.label)}</div>')
    color = "#ef5350" if pinched else "#f5b942"
    for x, y in cursors:
        parts.append(
            f'<div style="position:absolute;left:{x / WIDTH:.3%};top:{y / HEIGHT:.3%};'
            'width:18px;height:18px;transform:translate(-50%,-50%);border-radius:50%;'
            f'border:3px solid {color}"></div>')
    parts.append("</div>")
    return "".join(parts)


def text_html(text):
    return ('<div dir="auto" style="min-height:64px;max-height:140px;overflow:auto;'
            'white-space:pre-wrap;background:#181b24;border:1px solid #2c3140;border-radius:10px;'
            f'padding:12px 16px;font-size:26px">{html.escape(text) or "&nbsp;"}</div>')
