# How the games are made

## Branches
- `main` always builds. It cannot be force-pushed or deleted, and needs the `game / validate` check.
- `develop` collects finished work. `feature/*`, `fix/*` and `release/*` branch from it, and come back by pull request.

## Engine
- Each game keeps its own copy of the engine in `addons/bt_engine`, pinned by `engine.lock`.
- To upgrade: `tools/sync_engine.sh vX.Y.Z`, set the same tag in `.github/workflows/*.yml`, run the tests, open a pull request.
- Engine changes are released from `baniantree-game-engine` first. A game never edits its copy.

## Builds
- Every push runs the project check, the tests and a smoke run. Playable games also get a debug APK and a web build.
- `Release` with `dry_run` on tests the Play Store build with a throwaway key. A `vX.Y.Z` tag makes a draft release and needs the signing secrets.
- Nothing runs on a timer.

## Art
- Pictures are made in ChatGPT. Every prompt goes in `asset-prompts/prompts.json`, originals in `documentation/originals/`.
- Every file needs a row in `ASSET_LICENSES.md`. Unknown licence means it is not used.

## Secrets
- Only in GitHub Actions secrets. No keys, certificates, passwords or tester details in any repository: they are all public.

## Website
1. The game's listing is `configurations/website.json`, with pictures in `documentation/store/`.
2. In `baniantree-games`, run *Publish a game* with the game and its tag. It checks the listing and opens a pull request.
3. Check the preview. Production goes out only after the owner approves it.
4. To undo, promote the previous deployment in Vercel, or revert the pull request.
