"""Populate the real GitHub metadata before publication. No network calls."""
import argparse
import json
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("owner", help="Actual GitHub account or organization")
parser.add_argument("repo", help="Actual GitHub repository name")
parser.add_argument("--maintainer", help="Actual GitHub user; defaults to owner")
args = parser.parse_args()
maintainer = args.maintainer or args.owner
if not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name) for name in (args.owner, maintainer)):
    parser.error("Invalid owner or maintainer")
if not re.fullmatch(r"[A-Za-z0-9_.-]+", args.repo) or args.repo in (".", ".."):
    parser.error("Invalid repository name")
root = Path(__file__).resolve().parents[1]
manifest = root / "custom_components" / "bwt_mixxo" / "manifest.json"
data = json.loads(manifest.read_text())
url = f"https://github.com/{args.owner}/{args.repo}"
data["documentation"] = url
data["issue_tracker"] = url + "/issues"
data["codeowners"] = ["@" + maintainer]
ordered = {"domain": data.pop("domain"), "name": data.pop("name")}
ordered.update(sorted(data.items()))
manifest.write_text(json.dumps(ordered, indent=2) + "\n")
print("Local metadata updated. Verify repository ownership, issue tracker and licensing before publication.")
