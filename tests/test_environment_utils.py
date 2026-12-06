from src.environment_utils import filter_dict_by_key, find_config_in_environment


class TestFilterDictByKey:
    def test_filters_prefixed(self) -> None:
        d = {"ACTION_TOKEN": "abc", "OTHER": "xyz"}
        result = filter_dict_by_key(d, "ACTION_")
        assert result == {"token": "abc"}

    def test_lowercase_keys(self) -> None:
        d = {"ACTION_GUILD_ID": "123"}
        result = filter_dict_by_key(d, "ACTION_")
        assert result == {"guild_id": "123"}

    def test_empty(self) -> None:
        assert filter_dict_by_key({}, "ACTION_") == {}


class TestFindConfigInEnvironment:
    def test_reads_env(self, monkeypatch) -> None:
        monkeypatch.setenv("ACTION_TEST_KEY", "test_value")
        result = find_config_in_environment()
        assert result.get("test_key") == "test_value"

    def test_ignores_non_prefixed(self, monkeypatch) -> None:
        monkeypatch.setenv("REGULAR_VAR", "nope")
        result = find_config_in_environment()
        assert "regular_var" not in result
