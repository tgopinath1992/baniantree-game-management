# BanianTree Game Management

The central place for the 15 Progression Universe games.

- [Dashboard](DASHBOARD.md): status, version, builds and test APKs, read from the repositories
- [Project board](https://github.com/orgs/tgopinath1992/projects/1)
- [Development standards](standards/development.md)
- [Shared engine](https://github.com/tgopinath1992/baniantree-game-engine)
- `games.json`: the games, their order and their core ideas

| Tool | What it does |
|---|---|
| `tools/dashboard.py` | Rewrites the dashboard |
| `tools/new_game.py <slug> <out> <template>` | Creates a game's standard structure from a finished game |
| `tools/setup_github.py` | Creates labels, milestones, issues, board cards and branch protection. Safe to run again |
