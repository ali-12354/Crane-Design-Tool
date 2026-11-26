from math import isfinite

RANGES = {
    "capacity_t": (1.0, 20.0),
    "span_m": (5.0, 30.0),
    "lifting_height_m": (3.0, 20.0),
    "end_approach_m": (0.1, 1.5),
}
REQUIRED = ("name", "capacity_t", "span_m", "lifting_height_m")


class ValidationError(ValueError):
    def __init__(self, errors):
        self.errors = errors
        super().__init__("Input validation failed")


def validate_design(payload):
    if not isinstance(payload, dict):
        raise ValidationError({"body": "Request body must be a JSON object."})
    errors, cleaned = {}, {}

    for field in REQUIRED:
        if field not in payload or payload[field] is None or (field == "name" and not str(payload[field]).strip()):
            errors[field] = "This field is required."

    name = payload.get("name")
    if name is not None:
        if not isinstance(name, str):
            errors["name"] = "Name must be text."
        elif not name.strip():
            errors["name"] = "Name cannot be empty."
        elif len(name.strip()) > 100:
            errors["name"] = "Name must be 100 characters or fewer."
        else:
            cleaned["name"] = name.strip()

    for field, (minimum, maximum) in RANGES.items():
        if field not in payload and field == "end_approach_m":
            cleaned[field] = 0.235
            continue
        if field not in payload:
            continue
        value = payload[field]
        if isinstance(value, bool):
            errors[field] = "Must be a number, not a boolean."
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            errors[field] = "Must be a valid number."
            continue
        if not isfinite(number):
            errors[field] = "Must be a finite number."
        elif not minimum <= number <= maximum:
            errors[field] = f"Must be between {minimum:g} and {maximum:g}."
        else:
            cleaned[field] = number

    if "lifting_height_m" in cleaned and "span_m" in cleaned:
        # Basic plausibility guard for this simplified concept model, not a structural rule.
        if cleaned["lifting_height_m"] > cleaned["span_m"] * 2:
            errors["lifting_height_m"] = "For this concept model, lifting height cannot exceed twice the span."

    if errors:
        raise ValidationError(errors)
    return cleaned
