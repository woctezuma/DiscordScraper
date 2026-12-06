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


async def scrape(conf: dict[str, Any], guild: Guild) -> list[Member]:
    logger.scraper("Starting...")
    members = await guild.fetch_members(
        [random.choice(guild.channels)]
        if conf["channel_id"] != 0
        else conf["channel_id"],
    )
    members = [member for member in members if not member.bot]
    logger.success("Fetched members successfully")
    return members


def filter_members(
    members: list[Member],
    config: dict[str, Any],
) -> list[Member]:
    filtered = members
    if config.get("skip_bots", True):
        filtered = [m for m in filtered if not m.bot]
    if config.get("min_join_days"):
        cutoff = datetime.datetime.now(datetime.UTC) - datetime.timedelta(
            days=config["min_join_days"],
        )
        filtered = [m for m in filtered if m.joined_at and m.joined_at >= cutoff]
    if config.get("required_roles"):
        required = set(config["required_roles"])
        filtered = [
            m for m in filtered if required.intersection({r.name for r in m.roles})
        ]
    return filtered


async def scrape_member_profile(
    member: Member,
    config: dict[str, Any],
    data: dict[str, Any],
) -> bool:
    if not config["download_bio"]:
        return False

    for attempt in range(MAX_RETRIES):
        try:
            member_profile = await create_member_file(
                member,
                save_to_disk=False,
            )
            if member_profile:
                data[str(member.id)] = member_profile
                if config["webhook_id"]:
                    trigger_warning = find_trigger_warning(member_profile)
                    if trigger_warning:
                        post_message_to_discord(
                            trigger_warning,
                            config["webhook_id"],
                        )
            else:
                return True
        except HTTPException as e:
            if is_rate_limited(e):
                await wait_for_rate_limit(e, attempt, BASE_DELAY_SECONDS)
                continue
            print(f"Error encountered for member ID = {member.id}.")
            return False
    print(f"Max retries exceeded for member ID = {member.id}.")
    return False


@client.event
async def on_ready() -> None:
    logger.scraper(f"Logged in as {client.user}")

    config = get_account_settings()
    guild_id = config["guild_id"]

    guild = client.get_guild(int(guild_id))
    try:
        members = await scrape(config, guild)
    except InvalidData:
        logger.scraper("The list of members could not be scraped from the guild.")
        members = []

    create_guild_directory(guild)

    if members:
        print(f"{len(members)} guild members are online.")
        save_members_dict(members, get_guild_members_fname(guild))

    member_ids = set(load_member_ids_from_disk())

    if member_ids:
        logger.scraper("Focusing on member IDs found on the local disk.")
        member_ids.update([e.id for e in members])
        members = [DummyMember(i, guild) for i in member_ids]

    members = filter_out_specific_ids(
        members,
        set(load_skipped_member_ids_from_disk()).union(load_known_ids()),
    )

    members = filter_members(members, config)

    data = load_aggregate_from_disk()
    completed_ids = set(load_progress_from_disk())
    members = [m for m in members if str(m.id) not in completed_ids]

    counter = 0
    random.shuffle(members)
    semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

    async def process_with_semaphore(member: Member) -> bool:
        async with semaphore:
            result = await scrape_member_profile(member, config, data)
            if result:
                save_progress_to_disk(str(member.id))
            return result

    tasks = [
        process_with_semaphore(member)
        for member in track(
            members,
            description="[bold white][Scraper] Scraping profiles...[/]",
        )
    ]

    results = await asyncio.gather(*tasks)
    counter = sum(1 for r in results if r)

    if counter >= config["max_num_requests"]:
        print(f"Stop after {counter} requests were made.")

    print(f"{len(data)} scraped profiles in total.")
    save_aggregate_to_disk(data)

    logger.success("Finished scraping members profiles and data.\n")
    await client.close()
