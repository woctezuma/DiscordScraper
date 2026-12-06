from src.inspect_utils import (
    has_problematic_bio,
    has_problematic_name,
    has_problematic_pronouns,
    has_spambot_bio,
    has_spambot_pronouns,
)


class TestHasProblematicName:
    def test_match(self) -> None:
        data = {
            "name": "test_hitler_user",
            "global_name": None,
            "nick": None,
            "legacy_username": None,
        }
        assert has_problematic_name("hitler", data) is True

    def test_no_match(self) -> None:
        data = {
            "name": "normal_user",
            "global_name": None,
            "nick": None,
            "legacy_username": None,
        }
        assert has_problematic_name("hitler", data) is False


class TestHasProblematicBio:
    def test_match(self) -> None:
        data = {"bio": "I support nazi ideology", "guild_bio": None}
        assert has_problematic_bio("nazi", data) is True

    def test_no_match(self) -> None:
        data = {"bio": "I like cats", "guild_bio": None}
        assert has_problematic_bio("nazi", data) is False


class TestHasProblematicPronouns:
    def test_separator_removed(self) -> None:
        data = {"pronouns": "she/her", "guild_pronouns": None}
        assert has_problematic_pronouns("she/her", data) is True

    def test_altered_separator(self) -> None:
        data = {"pronouns": "sh/e/her", "guild_pronouns": None}
        assert has_problematic_pronouns("she", data) is True


class TestHasSpambotBio:
    def test_exact_match(self) -> None:
        data = {"bio": "she/her", "guild_bio": None}
        assert has_spambot_bio("she/her", data) is True

    def test_no_partial(self) -> None:
        data = {"bio": "she/her extra text", "guild_bio": None}
        assert has_spambot_bio("she/her", data) is False


class TestHasSpambotPronouns:
    def test_exact_match(self) -> None:
        data = {"pronouns": "she", "guild_pronouns": None}
        assert has_spambot_pronouns("she", data) is True

    def test_no_match(self) -> None:
        data = {"pronouns": "she/her", "guild_pronouns": None}
        assert has_spambot_pronouns("she", data) is False
