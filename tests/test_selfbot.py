import asyncio
import datetime
from functools import cache
from types import SimpleNamespace

import pytest

import internal.selfbot as selfbot
from internal.utils import DummyMember


class FakeMember:
    def __init__(
        self,
        member_id: int,
        *,
        bot: bool = False,
        joined_at: datetime.datetime | None = None,
        roles: tuple[SimpleNamespace, ...] = (),
    ) -> None:
        self.id = member_id
        self.bot = bot
        self.joined_at = joined_at
        self.roles = roles


class FakeGuild:
    def __init__(self, members: list[FakeMember]) -> None:
        self.members = members
        self.channels = []

    async def fetch_members(self, _limit: object) -> list[FakeMember]:
        return self.members


class FakeHTTPException(Exception):
    pass


class TestScrapeMemberProfile:
    def test_success_returns_after_one_request(self, monkeypatch) -> None:
        calls = 0

        @cache
        async def fake_create_member_file(member, *, save_to_disk: bool):
            nonlocal calls
            calls += 1
            return {"id": member.id, "name": "test"}

        monkeypatch.setattr(selfbot, "create_member_file", fake_create_member_file)
        data = {}
        result = asyncio.run(
            selfbot.scrape_member_profile(
                FakeMember(123),
                {"download_bio": True, "webhook_id": ""},
                data,
                selfbot.RequestBudget(3),
            ),
        )

        assert result is True
        assert calls == 1
        assert data == {"123": {"id": 123, "name": "test"}}

    def test_rate_limit_retry_succeeds_within_budget(self, monkeypatch) -> None:
        calls = 0
        waits = []

        async def fake_create_member_file(member, *, save_to_disk: bool):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise FakeHTTPException
            return {"id": member.id}

        async def fake_wait(error, attempt: int, base_delay: int) -> None:
            waits.append(attempt)

        monkeypatch.setattr(selfbot, "HTTPException", FakeHTTPException)
        monkeypatch.setattr(selfbot, "create_member_file", fake_create_member_file)
        monkeypatch.setattr(selfbot, "is_rate_limited", lambda error: True)
        monkeypatch.setattr(selfbot, "wait_for_rate_limit", fake_wait)
        budget = selfbot.RequestBudget(2)

        result = asyncio.run(
            selfbot.scrape_member_profile(
                FakeMember(123),
                {"download_bio": True, "webhook_id": ""},
                {},
                budget,
            ),
        )

        assert result is True
        assert calls == 2
        assert budget.count == 2
        assert waits == [0]

    def test_request_budget_includes_rate_limit_retries(self, monkeypatch) -> None:
        calls = 0
        waits = []

        async def fake_create_member_file(member, *, save_to_disk: bool):
            nonlocal calls
            calls += 1
            raise FakeHTTPException

        async def fake_wait(error, attempt: int, base_delay: int) -> None:
            waits.append(attempt)

        monkeypatch.setattr(selfbot, "HTTPException", FakeHTTPException)
        monkeypatch.setattr(selfbot, "create_member_file", fake_create_member_file)
        monkeypatch.setattr(selfbot, "is_rate_limited", lambda error: True)
        monkeypatch.setattr(selfbot, "wait_for_rate_limit", fake_wait)
        budget = selfbot.RequestBudget(2)

        result = asyncio.run(
            selfbot.scrape_member_profile(
                FakeMember(123),
                {"download_bio": True, "webhook_id": ""},
                {},
                budget,
            ),
        )

        assert result is False
        assert calls == 2
        assert budget.count == 2
        assert waits == [0]


class TestProcessMember:
    def test_aggregate_checkpoint_precedes_progress(self, monkeypatch) -> None:
        events = []

        async def fake_scrape_member_profile(member, config, data, budget) -> bool:
            return True

        monkeypatch.setattr(
            selfbot,
            "scrape_member_profile",
            fake_scrape_member_profile,
        )
        monkeypatch.setattr(
            selfbot,
            "save_aggregate_to_disk",
            lambda data: events.append("aggregate"),
        )
        monkeypatch.setattr(
            selfbot,
            "save_progress_to_disk",
            lambda member_id: events.append("progress"),
        )

        result = asyncio.run(
            selfbot.process_member(
                FakeMember(123),
                {},
                {},
                asyncio.Semaphore(1),
                selfbot.RequestBudget(1),
            ),
        )

        assert result is True
        assert events == ["aggregate", "progress"]

    def test_failed_checkpoint_does_not_write_progress(self, monkeypatch) -> None:
        progress_written = False

        async def fake_scrape_member_profile(member, config, data, budget) -> bool:
            return True

        def fail_checkpoint(data) -> None:
            raise RuntimeError("write failed")

        def record_progress(member_id: str) -> None:
            nonlocal progress_written
            progress_written = True

        monkeypatch.setattr(
            selfbot,
            "scrape_member_profile",
            fake_scrape_member_profile,
        )
        monkeypatch.setattr(selfbot, "save_aggregate_to_disk", fail_checkpoint)
        monkeypatch.setattr(selfbot, "save_progress_to_disk", record_progress)

        with pytest.raises(RuntimeError, match="write failed"):
            asyncio.run(
                selfbot.process_member(
                    FakeMember(123),
                    {},
                    {},
                    asyncio.Semaphore(1),
                    selfbot.RequestBudget(1),
                ),
            )

        assert progress_written is False

    def test_concurrent_members_share_request_budget(self, monkeypatch) -> None:
        calls = 0

        async def fake_create_member_file(member, *, save_to_disk: bool):
            nonlocal calls
            calls += 1
            await asyncio.sleep(0)
            return {"id": member.id}

        monkeypatch.setattr(selfbot, "create_member_file", fake_create_member_file)
        monkeypatch.setattr(selfbot, "save_aggregate_to_disk", lambda data: None)
        monkeypatch.setattr(selfbot, "save_progress_to_disk", lambda member_id: None)
        budget = selfbot.RequestBudget(2)
        data = {}
        semaphore = asyncio.Semaphore(4)

        async def run_members() -> list[bool]:
            return await asyncio.gather(
                *[
                    selfbot.process_member(
                        FakeMember(member_id),
                        {"download_bio": True, "webhook_id": ""},
                        data,
                        semaphore,
                        budget,
                    )
                    for member_id in range(4)
                ],
            )

        results = asyncio.run(run_members())

        assert calls == 2
        assert budget.count == 2
        assert sum(results) == 2
        assert len(data) == 2


class TestMemberFiltering:
    def test_dummy_members_do_not_crash_filters(self) -> None:
        dummy = DummyMember(123, object())

        assert selfbot.filter_members(
            [dummy],
            {"skip_bots": False, "min_join_days": 7},
        ) == []
        assert selfbot.filter_members(
            [dummy],
            {"skip_bots": False, "required_roles": ["admin"]},
        ) == []

    def test_id_mode_preserves_real_member_metadata(self) -> None:
        joined_at = datetime.datetime.now(datetime.UTC)
        member = FakeMember(
            123,
            joined_at=joined_at,
            roles=(SimpleNamespace(name="admin"),),
        )
        focused = selfbot.focus_on_member_ids([member], {123, 456}, object())

        assert any(item is member for item in focused)
        assert any(isinstance(item, DummyMember) for item in focused)
        assert selfbot.filter_members(
            focused,
            {
                "skip_bots": False,
                "min_join_days": 7,
                "required_roles": ["admin"],
            },
        ) == [member]

    def test_bot_filter_is_configurable(self) -> None:
        human = FakeMember(123)
        bot = FakeMember(456, bot=True)
        guild = FakeGuild([human, bot])

        scraped = asyncio.run(selfbot.scrape({"channel_id": 0}, guild))

        assert scraped == [human, bot]
        assert selfbot.filter_members(scraped, {"skip_bots": False}) == [human, bot]
        assert selfbot.filter_members(scraped, {"skip_bots": True}) == [human]


class TestConcurrencyConfig:
    def test_uses_configured_limit(self) -> None:
        assert selfbot.get_concurrency_limit({"concurrency_limit": 2}) == 2
        assert selfbot.get_concurrency_limit({"concurrency_limit": "3"}) == 3

    def test_default_and_minimum_limits(self) -> None:
        assert selfbot.get_concurrency_limit({}) == selfbot.CONCURRENCY_LIMIT
        assert selfbot.get_concurrency_limit({"concurrency_limit": 0}) == 1
