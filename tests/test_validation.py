import pytest
from app.validation import validate_design, ValidationError


def test_valid_payload(valid_payload):
    assert validate_design(valid_payload)['span_m'] == 25.0

@pytest.mark.parametrize(('field','value'), [
    ('capacity_t',0),('capacity_t',21),('span_m',4),('span_m',31),
    ('lifting_height_m',2),('lifting_height_m',21),('end_approach_m',0),('end_approach_m',2),
])
def test_range_validation(valid_payload, field, value):
    valid_payload[field] = value
    with pytest.raises(ValidationError) as exc:
        validate_design(valid_payload)
    assert field in exc.value.errors

@pytest.mark.parametrize('value', ['abc', None, float('nan'), float('inf'), True])
def test_rejects_invalid_numbers(valid_payload, value):
    valid_payload['span_m'] = value
    with pytest.raises(ValidationError):
        validate_design(valid_payload)

def test_rejects_missing_fields():
    with pytest.raises(ValidationError) as exc:
        validate_design({'name':'Only name'})
    assert {'capacity_t','span_m','lifting_height_m'} <= set(exc.value.errors)

def test_rejects_blank_and_long_names(valid_payload):
    for name in ('  ', 'x'*101):
        valid_payload['name'] = name
        with pytest.raises(ValidationError):
            validate_design(valid_payload)

def test_default_end_approach(valid_payload):
    valid_payload.pop('end_approach_m')
    assert validate_design(valid_payload)['end_approach_m'] == 0.235

def test_cross_field_rule(valid_payload):
    valid_payload['lifting_height_m'] = 20
    valid_payload['span_m'] = 5
    with pytest.raises(ValidationError) as exc:
        validate_design(valid_payload)
    assert 'lifting_height_m' in exc.value.errors

def test_non_object_payload_rejected():
    with pytest.raises(ValidationError):
        validate_design(['not', 'an', 'object'])
