import pytest

from routes import validate_password


def test_poprawne_haslo_bez_bledow():
    assert validate_password("Abcdefg1") == []


@pytest.mark.parametrize(
    "haslo, fragment",
    [
        ("Abc1", "8 znaków"),
        ("Abcdefgh", "cyfrę"),
        ("abcdefg1", "wielką literę"),
    ],
)
def test_pojedynczy_blad(haslo, fragment):
    errors = validate_password(haslo)
    assert len(errors) == 1
    assert fragment in errors[0]


def test_wiele_bledow_naraz():
    assert len(validate_password("abc")) == 3
