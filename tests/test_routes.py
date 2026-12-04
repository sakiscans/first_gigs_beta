


def test_home_page(client):  # pass
    response = client.get("/")
    assert response.status_code == 200
    assert b"FirstGigs" in response.data