import hashlib
import json
import os
import re
import subprocess
import sys


REPO = "repos/" + os.environ["GITHUB_REPOSITORY"]
REPO_ID = int(os.environ["GITHUB_REPOSITORY_ID"])
ROLLING = re.compile(r"(gtnothard(?:-.+)?)-([0-9a-f]{12})-([0-9a-f]{12})\.jar")
EXTRA = re.compile(r"-(?:dev|sources|javadoc|api|profdown|proguard|deobf|dev-preshadow|preshadow)\.jar$", re.I)


def get_all(path, field=None):
    data = subprocess.check_output(
        ["gh", "api", "--paginate", "--slurp", f"{REPO}/{path}?per_page=100"]
    )
    for page in json.loads(data):
        yield from page[field] if field else page


def remove(path, item):
    print(f"Remove {path}/{item['id']} {item['name']}", flush=True)
    if "--apply" in sys.argv:
        subprocess.run(["gh", "api", "--method", "DELETE", f"{REPO}/{path}/{item['id']}"], check=True)


def clean_rolling(assets, branches):
    versions = {
        hashlib.sha256(branch.encode()).hexdigest()[:12]: re.sub(r"[^A-Za-z0-9._-]+", "-", branch).strip("-")
        for branch in branches
    }
    kept = set()
    for asset in sorted(assets, key=lambda a: (a["created_at"], a["id"]), reverse=True):
        match = ROLLING.fullmatch(asset["name"])
        if not match:
            continue
        base, key, commit = match.groups()
        if key in versions and key not in kept:
            expected = "gtnothard-" + (versions[key] or commit)
            if base in (expected, re.sub(r"-[0-9a-fA-F]{7,40}$", "", expected)):
                kept.add(key)
                continue
        remove("releases/assets", asset)


def clean_releases(branches):
    for release in get_all("releases"):
        if release["draft"] or release.get("immutable"):
            continue
        assets = release["assets"]
        if release["tag_name"] == "dev-build":
            assets = list(get_all(f"releases/{release['id']}/assets"))
        uploaded = [a for a in assets if a["state"] == "uploaded" and a["uploader"]["login"] == "github-actions[bot]"]
        if release["tag_name"] == "dev-build":
            clean_rolling(uploaded, branches)
        else:
            client = f"gtnothard-{release['tag_name']}.jar"
            if any(a["name"] == client for a in uploaded):
                for asset in uploaded:
                    if EXTRA.sub(".jar", asset["name"]) == client and asset["name"] != client:
                        remove("releases/assets", asset)


def clean_artifacts(refs):
    artifacts = list(get_all("actions/artifacts", "artifacts"))
    for artifact in artifacts:
        run = artifact.get("workflow_run")
        if not run or not run.get("head_branch"):
            continue
        name = artifact["name"]
        deleted = run["head_repository_id"] == REPO_ID and run["head_branch"] not in refs
        if name.startswith("gtnothard-") and name.endswith(".jar"):
            if deleted or EXTRA.search(name):
                remove("actions/artifacts", artifact)
        elif name == f"{REPO_ID}-build-libs" or re.fullmatch(r"ae2things-dev-build-\d+-[0-9a-f]+", name):
            remove("actions/artifacts", artifact)
        elif deleted and name == f"{REPO_ID}-reports":
            remove("actions/artifacts", artifact)


if __name__ == "__main__":
    branches = {branch["name"] for branch in get_all("branches")}
    if not branches:
        raise SystemExit("No live branches found; refusing to prune downloads.")
    tags = {tag["name"] for tag in get_all("tags")}
    clean_releases(branches)
    clean_artifacts(branches | tags)
