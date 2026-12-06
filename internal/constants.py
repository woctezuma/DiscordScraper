OUTPUT_FOLDER_NAME = "DataScraped"
MEMBER_FOLDER_NAME = f"{OUTPUT_FOLDER_NAME}/profiles"
MEMBER_LIST_FNAME = "members.json"
AGGREGATED_PROFILES_FNAME = "profiles.json"
AVATAR_URL_LIST_FNAME = "avatars.txt"
BANNER_URL_LIST_FNAME = "banners.txt"
MONITORED_CONTENT_FNAME = "monitored_content.json"

header = """[bold white]
██████╗ ██╗███████╗ ██████╗ ██████╗ ██████╗ ██████╗     ███████╗ ██████╗██████╗  █████╗ ██████╗ ███████╗██████╗
██╔══██╗██║██╔════╝██╔════╝██╔═══██╗██╔══██╗██╔══██╗    ██╔════╝██╔════╝██╔══██╗██╔══██╗██╔══██╗██╔════╝██╔══██╗
██║  ██║██║███████╗██║     ██║   ██║██████╔╝██║  ██║    ███████╗██║     ██████╔╝███████║██████╔╝█████╗  ██████╔╝
██║  ██║██║╚════██║██║     ██║   ██║██╔══██╗██║  ██║    ╚════██║██║     ██╔══██╗██╔══██║██╔═══╝ ██╔══╝  ██╔══██╗
██████╔╝██║███████║╚██████╗╚██████╔╝██║  ██║██████╔╝    ███████║╚██████╗██║  ██║██║  ██║██║     ███████╗██║  ██║
╚═════╝ ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚═════╝     ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚══════╝╚═╝  ╚═╝
[/]"""
info = """[bold black]
🏴 Made by Sxvxge.
[/]"""

default_data = {
    "token": "",
    "guild_id": 0,
    "webhook_id": "",
    "max_num_requests": 50,
    "purge_old_data": False,
    "download_bio": True,
    "channel_id": 0,
    "skip_bots": True,
    "min_join_days": 0,
    "required_roles": [],
    "export_format": "json",
    "concurrency_limit": 5,
}
