from backend.database import db

def generate_css() -> str:
    """Generates the final CSS output based on the authoritative layout_state table."""
    state_list = db.get_layout_state()
    
    css_dict = {}
    for s in state_list:
        sel = s['selector']
        if sel not in css_dict:
            css_dict[sel] = []
        css_dict[sel].append(f"  {s['property']}: {s['value']};")
        
    lines = []
    for sel, props in css_dict.items():
        lines.append(f"{sel} {{")
        for prop in props:
            lines.append(prop)
        lines.append("}")
        lines.append("")
        
    return "\n".join(lines)
