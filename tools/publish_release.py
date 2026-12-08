#!/usr/bin/env python3
"""Publishes v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack and its v<ver> GitHub Release.

Uses git credentials dynamically at runtime (never persisted on disk or printed).
"""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OWNER = "v3n0m3n0"
REPO = "MiaUI-RG35XX-Unofficial-Update-Pack"


def read_version() -> str:
    return (REPO_ROOT / "version.txt").read_text(encoding="utf-8").strip()


def redact_token(text: str, token: str) -> str:
    if not token:
        return text
    return text.replace(token, "<REDACTED>")


def get_git_token() -> str:
    p = subprocess.Popen(
        ["git", "credential", "fill"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    out, _ = p.communicate(input="protocol=https\nhost=github.com\n")
    for line in out.splitlines():
        if line.startswith("password="):
            return line[9:]
    raise RuntimeError("Could not retrieve GitHub token from git credentials")


def verify_release_sums(release_dir: pathlib.Path, asset_names: list[str]) -> None:
    sums_file = release_dir / "SHA256SUMS.txt"
    if not sums_file.is_file():
        raise FileNotFoundError(f"Missing {sums_file}")
    parsed = {}
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, fname = line.split("  ", 1)
            parsed[fname] = digest
    for fname in asset_names:
        fpath = release_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing staged release asset: {fpath}")
        if fname != "SHA256SUMS.txt":
            actual = hashlib.sha256(fpath.read_bytes()).hexdigest()
            if parsed.get(fname) != actual:
                raise ValueError(f"SHA256 mismatch for {fname}; run tools/build_release.py first")


def _api_headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "MiaUI-Update-Publisher/1.0",
    }


def ensure_repo(owner: str, repo: str, headers: dict[str, str], dry_run: bool = False) -> None:
    url = f"https://api.github.com/repos/{owner}/{repo}"
    if dry_run:
        print(f"[DRY-RUN] Would verify/create GitHub repo {owner}/{repo}")
        return
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print(f"[OK] Found GitHub repo: {data['html_url']}")
            return
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise

    payload = json.dumps(
        {
            "name": repo,
            "description": (
                "Unofficial Updater.pak extension pack for MiaUI v3.0.0 on Anbernic RG35XX "
                "(Web Manager, Scraper Studio, Y INFO overlay, Two-Layer Cheats Engine)"
            ),
            "homepage": f"https://github.com/{owner}/{repo}",
            "private": False,
            "has_issues": True,
            "has_wiki": False,
        }
    ).encode("utf-8")
    create_req = urllib.request.Request(
        "https://api.github.com/user/repos",
        data=payload,
        headers={**headers, "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(create_req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        print(f"[OK] Created GitHub repo: {data['html_url']}")


def _git_push(owner: str, repo: str, tag: str) -> None:
    remote_url = f"https://github.com/{owner}/{repo}.git"
    remotes = subprocess.check_output(["git", "-C", str(REPO_ROOT), "remote"], text=True).splitlines()
    if "origin" not in remotes:
        subprocess.run(["git", "-C", str(REPO_ROOT), "remote", "add", "origin", remote_url], check=True)
    else:
        subprocess.run(["git", "-C", str(REPO_ROOT), "remote", "set-url", "origin", remote_url], check=True)

    subprocess.run(["git", "-C", str(REPO_ROOT), "push", "-u", "origin", "main"], check=True)
    existing_tags = subprocess.check_output(["git", "-C", str(REPO_ROOT), "tag", "--list", tag], text=True).splitlines()
    if tag not in existing_tags:
        subprocess.run(["git", "-C", str(REPO_ROOT), "tag", "-a", tag, "-m", f"Release {tag}"], check=True)
    subprocess.run(["git", "-C", str(REPO_ROOT), "push", "origin", tag], check=True)


def _content_type(fname: str) -> str:
    if fname.endswith(".zip"):
        return "application/zip"
    if fname.endswith(".tar.gz") or fname.endswith(".gz"):
        return "application/gzip"
    if fname.endswith(".md"):
        return "text/markdown"
    return "text/plain"


def publish_release(dry_run: bool = False) -> dict:
    ver = read_version()
    tag = f"v{ver}"
    release_dir = REPO_ROOT / "release"
    notes_file = REPO_ROOT / "docs" / "releases" / f"{tag}.md"
    if not notes_file.is_file():
        notes_file = REPO_ROOT / "RELEASE_NOTES.md"
    body = notes_file.read_text(encoding="utf-8")

    asset_names = [
        f"MiaUI-Unofficial-Update-Pack_v{ver}.zip",
        f"MiaUI-RG35XX-Extensions-src_v{ver}.tar.gz",
        "README.md",
        "SHA256SUMS.txt",
    ]
    verify_release_sums(release_dir, asset_names)

    summary = {
        "owner": OWNER,
        "repo": REPO,
        "tag": tag,
        "release_name": f"MiaUI RG35XX Unofficial Update Pack {tag} (for MiaUI v3.0.0)",
        "assets": asset_names,
    }

    if dry_run:
        ensure_repo(OWNER, REPO, {}, dry_run=True)
        print(f"[DRY-RUN] Verified release {tag} assets: {', '.join(asset_names)}")
        return summary

    token = get_git_token()
    headers = _api_headers(token)
    try:
        ensure_repo(OWNER, REPO, headers, dry_run=False)
        _git_push(OWNER, REPO, tag)

        release = None
        req = urllib.request.Request(
            f"https://api.github.com/repos/{OWNER}/{REPO}/releases/tags/{tag}",
            headers=headers,
        )
        try:
            with urllib.request.urlopen(req) as resp:
                release = json.loads(resp.read().decode("utf-8"))
                print(f"[OK] Found existing release ID {release['id']}")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise

        if not release:
            payload = json.dumps(
                {
                    "tag_name": tag,
                    "target_commitish": "main",
                    "name": summary["release_name"],
                    "body": body,
                    "draft": False,
                    "prerelease": False,
                }
            ).encode("utf-8")
            create_req = urllib.request.Request(
                f"https://api.github.com/repos/{OWNER}/{REPO}/releases",
                data=payload,
                headers={**headers, "Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(create_req) as resp:
                release = json.loads(resp.read().decode("utf-8"))
                print(f"[OK] Created release ID {release['id']}: {release['html_url']}")

        release_id = release["id"]
        upload_url_base = f"https://uploads.github.com/repos/{OWNER}/{REPO}/releases/{release_id}/assets"
        existing_assets = {a["name"]: a["id"] for a in release.get("assets", [])}

        uploaded_urls = []
        for fname in asset_names:
            fpath = release_dir / fname
            if fname in existing_assets:
                del_req = urllib.request.Request(
                    f"https://api.github.com/repos/{OWNER}/{REPO}/releases/assets/{existing_assets[fname]}",
                    headers=headers,
                    method="DELETE",
                )
                urllib.request.urlopen(del_req)
            data = fpath.read_bytes()
            up_req = urllib.request.Request(
                f"{upload_url_base}?name={fname}",
                data=data,
                headers={**headers, "Content-Type": _content_type(fname)},
                method="POST",
            )
            with urllib.request.urlopen(up_req) as resp:
                asset = json.loads(resp.read().decode("utf-8"))
                uploaded_urls.append(asset["browser_download_url"])
                print(f"[OK] Uploaded {fname} ({len(data)} B) -> {asset['browser_download_url']}")

        summary["html_url"] = release["html_url"]
        summary["asset_urls"] = uploaded_urls
        print(f"\nRelease {tag} published successfully: {release['html_url']}")
        return summary
    except Exception as exc:
        raise RuntimeError(redact_token(str(exc), token)) from None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Publish GitHub repo and release.")
    parser.add_argument("--dry-run", action="store_true", help="Validate assets without calling GitHub API")
    args = parser.parse_args(argv)
    publish_release(dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
