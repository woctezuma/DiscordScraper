import asyncio
import datetime
import random
from typing import Any

from discord import Client, Guild, Member
from discord.errors import HTTPException, InvalidData
from rich.progress import track

from internal.utils import (
    DummyMember,
    Logger,
    create_guild_directory,
    create_member_file,
    filter_out_specific_ids,
    get_account_settings,
    get_guild_members_fname,
    load_known_ids,
    load_member_ids_from_disk,
    load_progress_from_disk,
    load_skipped_member_ids_from_disk,
    save_members_dict,
    save_progress_to_disk,
)
from src.aggregate_utils import save_aggregate_to_disk
from src.discord_utils import post_message_to_discord
from src.inspect_utils import find_trigger_warning
from src.load_aggregate_from_disk import load_aggregate_from_disk
from src.rate_limit_utils import is_rate_limited, wait_for_rate_limit

client = Client(chunk_guilds_at_startup=False)
logger = Logger()

MAX_RETRIES = 3
BASE_DELAY_SECONDS = 5
CONCURRENCY_LIMIT = 5


class RequestBudget:
    def __init__(self, max_requests: int | str) -> None:
        self.max_requests = max(0, int(max_requests))
        self.count = 0

    def try_acquire(self) -> bool:
        if self.count >= self.max_requests:
            return False
        self.count += 1
        return True


def get_concurrency_limit(config: dict[str, Any]) -> int:
    return max(1, int(config.get("concurrency_limit", CONCURRENCY_LIMIT)))


async def scrape(conf: dict[str, Any], guild: Guild) -> list[Member]:
    logger.scraper("Starting...")
    members = await guild.fetch_members(
        [random.choice(guild.channels)]
        if conf["channel_id"] != 0
        else conf["channel_id"],
    )
    logger.success("Fetched members successfully")
    return members


def filter_members(
    members: list[Member | DummyMember],
    config: dict[str, Any],
) -> list[Member | DummyMember]:
    filtered = members
    if config.get("skip_bots", True):
        filtered = [m for m in filtered if not m.bot]
    min_join_days = max(0, int(config.get("min_join_days", 0)))
    if min_join_days:
        cutoff = datetime.datetime.now(datetime.UTC) - datetime.timedelta(
            days=min_join_days,
        )
        filtered = [
            m
            for m in filtered
            if (joined_at := getattr(m, "joined_at", None)) and joined_at >= cutoff
        ]
    if config.get("required_roles"):
        required = set(config["required_roles"])
        filtered = [
            m
            for m in filtered
            if required.intersection(
                {r.name for r in getattr(m, "roles", ())},
            )
        ]
    return filtered


def focus_on_member_ids(
    members: list[Member],
    member_ids: set[int],
    guild: Guild,
) -> list[Member | DummyMember]:
    members_by_id = {member.id: member for member in members}
    all_ids = member_ids.union(members_by_id)
    return [
        members_by_id[member_id]
        if member_id in members_by_id
        else DummyMember(member_id, guild)
        for member_id in all_ids
    ]


async def scrape_member_profile(
    member: Member | DummyMember,
    config: dict[str, Any],
    data: dict[str, Any],
    budget: RequestBudget,
) -> bool:
    if not config["download_bio"]:
        return False

    retry_exhausted = False
    for attempt in range(MAX_RETRIES):
        if not budget.try_acquire():
            return False
        try:
            member_profile = await create_member_file(
                member,
                save_to_disk=False,
            )
        except HTTPException as e:
            if not is_rate_limited(e):
                print(f"Error encountered for member ID = {member.id}.")
                return False
            if attempt == MAX_RETRIES - 1:
                retry_exhausted = True
                break
            if budget.count >= budget.max_requests:
                break
            await wait_for_rate_limit(e, attempt, BASE_DELAY_SECONDS)
            continue
        if not member_profile:
            return False
        data[str(member.id)] = member_profile
        if config.get("webhook_id"):
            trigger_warning = find_trigger_warning(member_profile)
            if trigger_warning:
                post_message_to_discord(
                    trigger_warning,
                    config["webhook_id"],
                )
        return True
    if retry_exhausted:
        print(f"Max retries exceeded for member ID = {member.id}.")
    return False


async def process_member(
    member: Member | DummyMember,
    config: dict[str, Any],
    data: dict[str, Any],
    semaphore: asyncio.Semaphore,
    budget: RequestBudget,
) -> bool:
    async with semaphore:
        result = await scrape_member_profile(member, config, data, budget)
        if result:
            save_aggregate_to_disk(data)
            save_progress_to_disk(str(member.id))
        return result


@client.event
async def on_ready() -> None:
    logger.scraper(f"Logged in as {client.user}")

    config = get_account_settings()
    guild_id = config["guild_id"]

    guild = client.get_guild(int(guild_id))
    if guild is None:
        message = f"Guild ID = {guild_id} could not be found."
        logger.error(message)
        await client.close()
        return

    try:
        scraped_members = await scrape(config, guild)
    except InvalidData:
        logger.scraper("The list of members could not be scraped from the guild.")
        scraped_members = []

    create_guild_directory(guild)

    if scraped_members:
        print(f"{len(scraped_members)} guild members are online.")
        save_members_dict(scraped_members, get_guild_members_fname(guild))

    members: list[Member | DummyMember] = []
    members.extend(scraped_members)
    member_ids = set(load_member_ids_from_disk())

    if member_ids:
        logger.scraper("Focusing on member IDs found on the local disk.")
        members = focus_on_member_ids(scraped_members, member_ids, guild)

    members = filter_out_specific_ids(
        members,
        set(load_skipped_member_ids_from_disk()).union(load_known_ids()),
    )

    members = filter_members(members, config)

    data = load_aggregate_from_disk()
    completed_ids = set(load_progress_from_disk())
    members = [m for m in members if str(m.id) not in completed_ids]

    random.shuffle(members)
    semaphore = asyncio.Semaphore(get_concurrency_limit(config))
    budget = RequestBudget(config["max_num_requests"])

    tasks = [
        process_member(member, config, data, semaphore, budget)
        for member in track(
            members,
            description="[bold white][Scraper] Scraping profiles...[/]",
        )
    ]

    await asyncio.gather(*tasks)

    if budget.count >= budget.max_requests:
        print(f"Stop after {budget.count} requests were made.")

    print(f"{len(data)} scraped profiles in total.")
    save_aggregate_to_disk(data)

    logger.success("Finished scraping members profiles and data.\n")
    await client.close()
