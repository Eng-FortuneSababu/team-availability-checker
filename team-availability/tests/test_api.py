import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path / "test.db")
    app.config["TESTING"] = True
    return app.test_client()


def test_get_members_returns_seeded_team(client):
    members = client.get("/members").get_json()
    assert len(members) >= 5
    assert all(isinstance(m["available"], bool) for m in members)


def test_patch_saves_availability(client):
    member = client.get("/members").get_json()[0]
    new_value = not member["available"]

    res = client.patch(f"/members/{member['id']}", json={"available": new_value})
    assert res.status_code == 200
    assert res.get_json()["available"] is new_value

    reloaded = {m["id"]: m for m in client.get("/members").get_json()}
    assert reloaded[member["id"]]["available"] is new_value


@pytest.mark.parametrize("body", [{"available": "yes"}, {"available": 1}, {}, None])
def test_patch_rejects_invalid_body(client, body):
    member_id = client.get("/members").get_json()[0]["id"]
    res = client.patch(f"/members/{member_id}", json=body)
    assert res.status_code == 400


def test_patch_unknown_member_returns_404(client):
    res = client.patch("/members/9999", json={"available": True})
    assert res.status_code == 404
