from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess


QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      contributionCalendar {
        totalContributions
      }
    }
    repositories(first: 1, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
    }
  }
}
"""


def main():
    now = datetime.now(timezone(timedelta(hours=7)))
    year_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    response = subprocess.run(
        [
            "gh", "api", "graphql",
            "-f", f"query={QUERY}",
            "-f", "login=ababilkhoerulimam",
            "-f", f"from={year_start.isoformat(timespec='seconds')}",
            "-f", f"to={now.isoformat(timespec='seconds')}",
        ],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
        timeout=45,
    )
    user = json.loads(response.stdout)["data"]["user"]
    contributions = user["contributionsCollection"]
    commits = contributions["totalCommitContributions"]
    activity = contributions["contributionCalendar"]["totalContributions"]
    repositories = user["repositories"]["totalCount"]

    readme_path = Path(__file__).resolve().parents[2] / "README.md"
    original = readme_path.read_text(encoding="utf-8")
    block = (
        "<!-- profile-stats:start -->\n"
        '<p align="center">'
        f"<strong>{commits:,}</strong> commit contributions in {now.year} &middot; "
        f"<strong>{activity:,}</strong> total contributions in {now.year} &middot; "
        f"<strong>{repositories:,}</strong> public repositories"
        "</p>\n"
        "<!-- profile-stats:end -->"
    )
    updated, matches = re.subn(
        r"<!-- profile-stats:start -->.*?<!-- profile-stats:end -->", block, original, flags=re.S
    )
    if matches != 1:
        raise ValueError(f"Expected one profile stats block, found {matches}")
    if updated != original:
        readme_path.write_text(updated, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
