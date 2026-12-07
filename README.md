# SpaceBoard

This repository updates a Vestaboard with space news, legislation, and launch information. The public board and its source descriptions are at [thomasgroberts.com/spaceboard](https://www.thomasgroberts.com/spaceboard).

## Run locally

Use Python 3.12. Create a virtual environment, install `requirements.txt`, and set the same environment variables used by the GitHub Actions workflow before running `python main.py`. A local `.env` file is supported and is ignored by Git. Running `main.py` can send a message to the physical board and changes `data.json`, `report.md`, and `index.html`.

## Services and configuration

| Service | Purpose | Configuration |
| --- | --- | --- |
| Vestaboard | Compose and publish messages | `VESTABOARD_API_KEY` GitHub secret |
| Aidy | Space policy updates | `AIDY_API_URL` and comma-separated `AIDY_TOPICS` GitHub secrets |
| Supercluster / Sanity | Launch countdowns | `SANITY_API_URL` GitHub secret; Chromium and ChromeDriver on the runner |
| SpaceNews, Breaking Defense, NYT | News headlines | Public RSS feeds |
| Payload Space | Space industry headlines, marked with a violet tile | Public RSS feed at `https://payloadspace.com/feed/` |

`TWITTER_USERS` is passed by the workflow but is not used by the current code. Never commit a `.env` file or API keys.

## GitHub Actions

The `update-vestaboard` workflow in `.github/workflows/main.yml` is triggered with `workflow_dispatch`. Its cron schedule is commented out; an external process has been dispatching it approximately every five minutes. The workflow installs dependencies, runs `main.py`, then commits the updated data and report. Check the **Install dependencies** and **Run orchestration script** steps when a run fails. A successful run should also result in a recent `Update persistent data` commit when the data changes.

The workflow pins Python 3.12 because the repository pins `lxml==5.3.0`, which has no Linux wheel for Python 3.14. If a feed fails, the script logs the error and tries another source. A Vestaboard HTTP error makes the workflow fail so it does not record an unpublished message as shown.
