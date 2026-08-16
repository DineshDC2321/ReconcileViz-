def check_responsive_constraint(device_type: str, property_name: str, value: str) -> tuple[bool, str]:
    """
    Checks if the proposed change violates responsive constraints.
    Returns (is_valid, reason_if_invalid)
    """
    value = value.strip().lower()
    
    if device_type == 'mobile':
        # Rule: Mobile cannot have fixed multi-column grid layouts
        if property_name == 'grid-template-columns':
            # E.g. '1fr 1fr' or '200px 200px'
            if len(value.split()) > 1:
                return False, "Mobile layouts do not support multi-column grids."
        
        # Rule: Fixed width exceeding typical mobile width is invalid
        if property_name == 'width' and 'px' in value:
            try:
                px = float(value.replace('px', ''))
                if px > 600:
                    return False, "Width exceeds mobile viewport bounds (>600px)."
            except ValueError:
                pass

    if device_type == 'tablet':
        if property_name == 'grid-template-columns':
            if len(value.split()) > 2:
                return False, "Tablet layouts support a maximum of 2 columns."

    # Desktop has no restrictions in this simple model
    return True, ""
