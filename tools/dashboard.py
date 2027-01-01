#!/usr/bin/env python3
"""Write DASHBOARD.md from the repositories themselves. Uses only public reads, through the gh command."""
import concurrent.futures, datetime, json, pathlib, subprocess
ORG = "tgopinath1992"; ROOT = pathlib.Path(__file__).parent.parent
def api(path, accept="application/vnd.github+json"):
    r = subprocess.run(["gh", "api", "-H", f"Accept: {accept}", path], capture_output=True, text=True)
    if r.returncode: return None
    return r.stdout if "raw" in accept else json.loads(r.stdout)
def row(g):
    slug = g["slug"]; base = f"repos/{ORG}/{slug}"; url = f"https://github.com/{ORG}/{slug}"
    info = json.loads(api(f"{base}/contents/configurations/game_info.json", "application/vnd.github.raw+json") or "{}")
    lock = json.loads(api(f"{base}/contents/engine.lock", "application/vnd.github.raw+json") or "{}")
    runs = (api(f"{base}/actions/workflows/build.yml/runs?branch=main&per_page=1") or {}).get("workflow_runs", [])
    rel = api(f"{base}/releases?per_page=1") or []
    repo = api(base) or {}
    build = f"[{runs[0]['conclusion'] or runs[0]['status']}]({runs[0]['html_url']})" if runs else "none"
    apk = next((f"[{r['tag_name']}]({a['browser_download_url']})" for r in rel for a in r["assets"] if a["name"].endswith(".apk")), "none")
    return f"| {g['order']} | [{g['title']}]({url}) | {info.get('status', '?')} | {info.get('version', '?')} | {lock.get('version', '?')} | {build} | {apk} | {repo.get('open_issues_count', '?')} |"
games = sorted(json.loads((ROOT / "games.json").read_text()), key=lambda g: g["order"])
with concurrent.futures.ThreadPoolExecutor(6) as ex: rows = list(ex.map(row, games))
if any("| ? |" in r for r in rows): raise SystemExit("could not read: " + "; ".join(r for r in rows if "| ? |" in r))
(ROOT / "DASHBOARD.md").write_text(f"""# Dashboard

Made by `tools/dashboard.py` on {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC. Do not edit by hand.

`planned` means the repository, tests and build setup exist, but there is no game to play yet.

| # | Game | Status | Version | Engine | Latest build | Test APK | Open issues |
|---|---|---|---|---|---|---|---|
""" + "\n".join(rows) + "\n")
print(f"{len(rows)} games")
