import asyncio
from types import SimpleNamespace

from internal.utils import create_member_file


class FakeProfileGuild:
    def __init__(self) -> None:
        self.calls = 0

    async def fetch_member_profile(
        self,
        member_id: int,
        *,
        with_mutual_friends: bool,
    ) -> SimpleNamespace:
        self.calls += 1
        return SimpleNamespace(
            legacy_username="legacy",
            name="bot",
            global_name=None,
            nick=None,
            metadata=SimpleNamespace(pronouns=None),
            guild_metadata=SimpleNamespace(pronouns=None),
            bio=None,
            guild_bio=None,
            banner=None,
            guild_banner=None,
            badges=[],
            connections=[],
        )


class FakeMember:
    def __init__(self, member_id: int, guild: FakeProfileGuild) -> None:
        self.id = member_id
        self.bot = True
        self.guild = guild


def test_bot_profiles_are_fetched_on_every_call() -> None:
    guild = FakeProfileGuild()
    member = FakeMember(123, guild)

    first = asyncio.run(create_member_file(member, save_to_disk=False))
    second = asyncio.run(create_member_file(member, save_to_disk=False))

    assert first["id"] == 123
    assert first["name"] == "bot"
    assert second["id"] == 123
    assert guild.calls == 2
