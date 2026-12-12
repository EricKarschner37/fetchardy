import json

import pytest

import fetchardy

GAME = {'rounds': [{'name': 'Final Jeopardy', 'round_type': 'FinalRound', 'category': 'RIVERS',
                    'clue': 'It flows north through Cairo', 'response': 'the Nile', 'default_max_wager': 3000}]}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('J_GAME_ROOT', str(tmp_path))
    monkeypatch.delenv('CORS_ALLOWED_ORIGINS', raising=False)
    for game_id in (12, 7):
        (tmp_path / f'{game_id}.json').write_text(json.dumps(GAME))
    (tmp_path / 'notes.txt').write_text('ignored')
    (tmp_path / '0099.json').write_text(json.dumps(GAME))
    (tmp_path / '1234.json').mkdir()
    (tmp_path / '2024\u00b2.json').write_text('ignored')
    return fetchardy.app.test_client()


def test_lists_stored_game_ids(client):
    assert client.get('/api/games').get_json() == {'game_ids': [7, 12]}


def test_returns_stored_game_with_id(client):
    response = client.get('/api/games/12')
    assert response.status_code == 200
    assert response.get_json() == {'game_id': 12, **GAME}


def test_missing_and_non_numeric_games_are_not_found(client):
    assert client.get('/api/games/99').status_code == 404
    assert client.get('/api/games/..%2Fsecret').status_code == 404


def test_random_game_is_a_stored_game(client):
    assert client.get('/api/games/random').get_json()['game_id'] in (7, 12)


def test_random_game_without_games_is_not_found(client, tmp_path):
    for path in tmp_path.glob('*.json'):
        if path.is_file():
            path.unlink()
    assert client.get('/api/games/random').status_code == 404


def test_allows_any_origin_by_default(client):
    response = client.get('/api/games', headers={'Origin': 'https://practice.example.com'})
    assert response.headers['Access-Control-Allow-Origin'] == '*'


def test_allows_only_configured_origins(client, monkeypatch):
    monkeypatch.setenv('CORS_ALLOWED_ORIGINS', 'https://practice.example.com, http://localhost:5173')
    allowed = client.get('/api/games', headers={'Origin': 'http://localhost:5173'})
    assert allowed.headers['Access-Control-Allow-Origin'] == 'http://localhost:5173'
    denied = client.get('/api/games', headers={'Origin': 'https://elsewhere.example.com'})
    assert 'Access-Control-Allow-Origin' not in denied.headers


def test_latest_game_id_ignores_other_files(client):
    assert fetchardy.get_latest_game_id() == 12


def test_missing_games_root_is_empty(client, tmp_path, monkeypatch):
    monkeypatch.setenv('J_GAME_ROOT', str(tmp_path / 'missing'))
    assert client.get('/api/games').get_json() == {'game_ids': []}
    assert client.get('/api/games/random').status_code == 404
