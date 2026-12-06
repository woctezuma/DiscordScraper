from src.check_raw_text_utils import check_perfect_match, check_word, standardize_text


class TestStandardizeText:
    def test_lowercase(self) -> None:
        assert standardize_text("HELLO", "") == "hello"

    def test_strip_characters(self) -> None:
        assert standardize_text("hello/", "/") == "hello"

    def test_strip_multiple(self) -> None:
        assert standardize_text("/hello/", "/") == "hello"

    def test_empty(self) -> None:
        assert standardize_text("", "") == ""


class TestCheckWord:
    def test_match_in_bio(self) -> None:
        data = {"bio": "I love programming", "name": "test"}
        assert check_word("programming", data, ["bio"]) is True

    def test_no_match(self) -> None:
        data = {"bio": "I love programming", "name": "test"}
        assert check_word("python", data, ["bio"]) is False

    def test_case_insensitive(self) -> None:
        data = {"bio": "I LOVE Programming"}
        assert check_word("programming", data, ["bio"]) is True

    def test_removed_characters_edge(self) -> None:
        data = {"pronouns": "/she/her/"}
        assert check_word("she/her", data, ["pronouns"], removed_characters="/") is True

    def test_none_field(self) -> None:
        data = {"bio": None}
        assert check_word("test", data, ["bio"]) is False

    def test_multiple_fields(self) -> None:
        data = {"bio": "hello", "guild_bio": "world"}
        assert check_word("world", data, ["bio", "guild_bio"]) is True


class TestCheckPerfectMatch:
    def test_exact_match(self) -> None:
        data = {"bio": "she/her"}
        assert check_perfect_match("she/her", data, ["bio"]) is True

    def test_no_partial_match(self) -> None:
        data = {"bio": "she/her/she"}
        assert check_perfect_match("she/her", data, ["bio"]) is False

    def test_case_insensitive_match(self) -> None:
        data = {"bio": "She/Her"}
        assert check_perfect_match("she/her", data, ["bio"]) is True

    def test_removed_characters_edge_match(self) -> None:
        data = {"pronouns": "/she/her/"}
        assert (
            check_perfect_match("she/her", data, ["pronouns"], removed_characters="/")
            is True
        )
