import pytest

from fractal_core import (
    camel_case_to_spaces,
    camel_to_snake,
    slug_is_valid,
    slugify,
    snake_to_camel,
)


@pytest.mark.parametrize(
    "value,expected",
    [
        ("CamelCase", "camel_case"),
        ("HTTPResponse", "http_response"),
        ("already_snake", "already_snake"),
        ("A", "a"),
        ("OAuthClient", "o_auth_client"),
    ],
)
def test_camel_to_snake(value, expected):
    assert camel_to_snake(value) == expected


@pytest.mark.parametrize(
    "value,expected",
    [
        ("snake_case", "SnakeCase"),
        ("single", "Single"),
        ("with_3_digits", "With3Digits"),
    ],
)
def test_snake_to_camel(value, expected):
    assert snake_to_camel(value) == expected


@pytest.mark.parametrize(
    "value,expected",
    [
        ("CamelCase", "camel case"),
        ("HTTPResponse", "http response"),
        ("Single", "single"),
    ],
)
def test_camel_case_to_spaces(value, expected):
    assert camel_case_to_spaces(value) == expected


@pytest.mark.parametrize(
    "value,expected",
    [
        ("Hello World", "hello-world"),
        ("  padded  ", "padded"),
        ("already-a-slug", "already-a-slug"),
        ("punctuation!?", "punctuation"),
        ("multiple   spaces", "multiple-spaces"),
    ],
)
def test_slugify(value, expected):
    assert slugify(value) == expected


def test_slugify_strips_accents_by_default():
    assert slugify("Café Münster") == "cafe-munster"


def test_slugify_keeps_unicode_when_asked():
    assert slugify("Café Münster", allow_unicode=True) == "café-münster"


@pytest.mark.parametrize("value", ["valid-slug", "with_underscores", "MiXeD123"])
def test_slug_is_valid(value):
    assert slug_is_valid(value)


@pytest.mark.parametrize("value", ["with spaces", "punctuation!", "", "slash/es"])
def test_slug_is_not_valid(value):
    assert not slug_is_valid(value)


def test_unicode_is_only_a_valid_slug_when_unicode_is_allowed():
    assert not slug_is_valid("café")
    assert slug_is_valid("café", allow_unicode=True)
