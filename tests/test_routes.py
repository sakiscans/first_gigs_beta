import pytest

PAGES = ["/", "/login", "/register", "/jobs"]


@pytest.mark.parametrize("path", PAGES)
def test_page_loads(client, path):
    assert client.get(path).status_code == 200


def test_unknown_page_will_return_a_404(client):
    assert client.get("/does-not-exist").status_code == 404
