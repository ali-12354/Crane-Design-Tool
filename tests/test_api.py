import pytest


def create(client, payload):
    return client.post('/api/designs', json=payload)


def test_health(client):
    response=client.get('/api/health')
    assert response.status_code == 200 and response.json['status']=='ok'

def test_create_list_get_update_delete(client, valid_payload):
    created=create(client,valid_payload)
    assert created.status_code==201
    design_id=created.json['item']['id']
    assert client.get('/api/designs').json['count']==1
    assert client.get(f'/api/designs/{design_id}').json['item']['name']=='Test crane'
    changed={**valid_payload,'name':'Updated crane','span_m':20}
    updated=client.put(f'/api/designs/{design_id}',json=changed)
    assert updated.status_code==200
    assert updated.json['item']['name']=='Updated crane'
    assert updated.json['item']['span_m']==20
    assert client.delete(f'/api/designs/{design_id}').status_code==204
    assert client.get(f'/api/designs/{design_id}').status_code==404

def test_invalid_create_is_rejected(client, valid_payload):
    valid_payload['capacity_t']=100
    response=create(client,valid_payload)
    assert response.status_code==422
    assert 'capacity_t' in response.json['fields']
    assert client.get('/api/designs').json['count']==0

@pytest.mark.parametrize('method,path', [('get','/api/designs/999'),('put','/api/designs/999'),('delete','/api/designs/999')])
def test_missing_design_returns_404(client, method, path, valid_payload):
    response=getattr(client,method)(path,json=valid_payload) if method=='put' else getattr(client,method)(path)
    assert response.status_code==404

def test_rejects_wrong_content_type(client):
    response=client.post('/api/designs',data='{}',content_type='text/plain')
    assert response.status_code==415

def test_rejects_malformed_json(client):
    response=client.post('/api/designs',data='{bad json',content_type='application/json')
    assert response.status_code==400

def test_update_validation_does_not_change_saved_record(client, valid_payload):
    design_id=create(client,valid_payload).json['item']['id']
    invalid={**valid_payload,'span_m':99}
    assert client.put(f'/api/designs/{design_id}',json=invalid).status_code==422
    assert client.get(f'/api/designs/{design_id}').json['item']['span_m']==25

def test_preview_returns_svg(client, valid_payload):
    response = client.post('/api/preview', json=valid_payload)
    assert response.status_code == 200
    assert response.mimetype == 'image/svg+xml'
    assert b'FRONT ELEVATION' in response.data


def test_preview_rejects_invalid_input(client, valid_payload):
    valid_payload['span_m'] = 100
    response = client.post('/api/preview', json=valid_payload)
    assert response.status_code == 422


def test_saved_drawing_endpoint(client, valid_payload):
    design_id = create(client, valid_payload).json['item']['id']
    response = client.get(f'/api/designs/{design_id}/drawing')
    assert response.status_code == 200
    assert response.mimetype == 'image/svg+xml'
    assert b'25000 mm' in response.data


def test_saved_drawing_missing_design_returns_404(client):
    assert client.get('/api/designs/9876/drawing').status_code == 404


def test_home_page_loads(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Crane Design Studio' in response.data
