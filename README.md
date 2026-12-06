# Discord: Scraper of Guild Members' Metadata

This repository contains Python code to scrape metadata of all the members in a specific guild's channel on Discord.

## Features

- Specify which guild (server) and which channel to scrape from in a `JSON` config file.
- Scrape nickname, handle, bio, picture for every member, then save the results to a `TXT` file.
- Export scraped profiles to `JSON`, `CSV`, or `TXT` formats.
- Automatic rate-limit handling with exponential backoff on `429` errors.
- Resume support: progress is saved to disk so interrupted runs can continue.
- Async concurrent scraping with a configurable semaphore limit.
- Member filtering: skip bots, filter by join date or required roles.
- Cross-guild duplicate detection to find members appearing in multiple servers.
- Unit tests for spam detection and text processing logic.

> [!Important]
> Bios are [heavily rate-limited][discord-api-docs]. The scraper now handles `429` errors automatically with exponential backoff.

## Requirements

-   Install the latest version of [Python 3.X][python-download].
-   Install the required packages:

```bash
pip install -r requirements.txt
```

> [!Tip]
> You may want to download some packages from [a third-party website][python-libs].
> Typically:
> - `frozenlist‑1.3.0‑py3‑none‑any.whl`
> - `multidict‑6.0.2‑py3‑none‑any.whl`

- Rename `config.json.example` to `config.json` and edit the required settings.

> [!Note]
> The `token` is the value of [`Authorization`][discord-token] as found in the `Headers` of your browser requests.

> [!Note]
> Input `channel_id` if you wish to scrape members from a particular channel. Otherwise, leave it to `0`.

> [!Important]
> For pictures, the image format is always `PNG`, no matter the file extension which you ask for via the JSON config.

## Usage

- Run the following script:

```bash
python main.py 
```

> [!Warning]
> About 300 bios can be downloaded before reaching the rate-limit and getting error `429 Too Many Requests` for an hour.

> [!Caution]
> Using selfbots is against Discord's Terms of Service, **use this project at your own risk**!

- To display a list of spammers identified by Discord, run the following script:

```bash
python display_spammers.py 
```

> [!Tip]
> If this is your sole objective, set `download_bio` and `download_pfp` to `false` to speed the process up.

- To export a list of avatar URLs, run the following script:

```bash
python export_avatar_urls.py
```

> [!Tip]
> This allows to rely on another tool, e.g. [`img2dataset`][github-img2dataset], to download the avatar images.

- To export scraped profiles in a specific format (`json`, `csv`, or `txt`):

```bash
python export_profiles.py csv
```

- To find members appearing in multiple guilds (cross-guild duplicates):

```bash
python display_duplicates.py
```

## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `token` | Discord authorization token | `""` |
| `guild_id` | Target guild (server) ID | `0` |
| `webhook_id` | Webhook for trigger warnings | `""` |
| `max_num_requests` | Max profile requests per run | `50` |
| `purge_old_data` | Clear old data before scraping | `false` |
| `download_bio` | Whether to download member bios | `true` |
| `channel_id` | Specific channel ID (0 = all) | `0` |
| `skip_bots` | Skip bot accounts | `true` |
| `min_join_days` | Only scrape members who joined within N days (0 = all) | `0` |
| `required_roles` | Only scrape members with at least one of these roles | `[]` |
| `export_format` | Default export format (`json`/`csv`/`txt`) | `"json"` |
| `concurrency_limit` | Max concurrent profile requests | `5` |

## Testing

Run the unit tests with:

```bash
pytest
```

## Screenshots

<img src='assets/console.png' style="width: 90%">
<img src='assets/guild_folder.png' style="width: 90%">

<!-- Definitions -->

[python-download]: <https://www.python.org/downloads/>
[python-libs]: <https://www.lfd.uci.edu/~gohlke/pythonlibs/>
[github-img2dataset]: <https://github.com/rom1504/img2dataset>
[discord-token]: <https://developer.mozilla.org/docs/Web/HTTP/Headers/Authorization>
[discord-api-docs]: <https://github.com/discord/discord-api-docs/issues/3095>
