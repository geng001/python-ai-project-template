from sample.greet import greet


def test_greet() -> None:
    assert greet("project") == "Hello, project"
