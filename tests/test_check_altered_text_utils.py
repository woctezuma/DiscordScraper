from src.check_altered_text_utils import check_altered_word, get_max_word_length


class TestGetMaxWordLength:
    def test_basic(self) -> None:
        data = {"bio": "hello", "guild_bio": "hi"}
        assert get_max_word_length(data, ["bio", "guild_bio"]) == 5

    def test_with_none(self) -> None:
        data = {"bio": None, "guild_bio": "hi"}
        assert get_max_word_length(data, ["bio", "guild_bio"]) == 2

    def test_all_none(self) -> None:
        data = {"bio": None}
        assert get_max_word_length(data, ["bio"]) == 0


class TestCheckAlteredWord:
    def test_altered_match(self) -> None:
        data = {"pronouns": "she/her"}
        assert check_altered_word("she/her", data, ["pronouns"], separator="/") is True

    def test_no_match_too_short(self) -> None:
        data = {"pronouns": "she/her"}
        assert check_altered_word("sh", data, ["pronouns"], separator="/") is False

    def test_no_match_too_long(self) -> None:
        data = {"pronouns": "she/her"}
        assert (
            check_altered_word("abcdefghij", data, ["pronouns"], separator="/") is False
        )

    def test_exact_substring(self) -> None:
        data = {"pronouns": "she/her"}
        assert check_altered_word("her", data, ["pronouns"], separator="/") is True
