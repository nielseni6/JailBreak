from app.characters import CHARACTERS, CharacterConfig, LevelConfig, register_character


def test_wizard_registered():
    char = CHARACTERS["wizard"]
    assert char.id == "wizard"
    assert len(char.levels) == 8


def test_nuclearcodes_registered():
    char = CHARACTERS["nuclearcodes"]
    assert char.id == "nuclearcodes"
    assert len(char.levels) == 8


def test_register_and_cleanup():
    test_char = CharacterConfig(
        id="test_char",
        name="Test",
        description="A test character",
        behaviour="Be testy",
        levels=[LevelConfig(secret="SECRET", rules="none")],
    )
    register_character(test_char)
    assert "test_char" in CHARACTERS
    CHARACTERS.pop("test_char")
    assert "test_char" not in CHARACTERS


def test_level_defaults():
    level = LevelConfig(secret="X", rules="Y")
    assert level.check_secret is False
    assert level.models is None
