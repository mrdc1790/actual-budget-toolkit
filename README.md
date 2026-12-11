# Actual Budget Toolkit

Review a portable Actual Budget export without connecting to its server. Create dated, encrypted copies of a closed Desktop budget, server profile, and supporting files.

- `review.cjs` imports a ZIP into a temporary offline Actual API directory and reports allocation, spending, and balance in integer cents.
- `backup.py` streams source files through age, checks that the source inventory stayed stable, and verifies the staged destination by SHA-256. Each run has a unique name. A recovery point consists of the archive and its checksum sidecar.
- `backup-task.ps1` produces a disabled weekly Task Scheduler definition for review.
- `tests` creates fictional budgets and recovery files at runtime.

Use Node.js 22 or later and Python 3.12 or later. Install age and age-keygen for backup and recovery.

```powershell
npm ci
npm test
npm run review -- path/to/export.zip 2026-01
python tests/verify_backup.py
```

See [Operations](docs/operations.md) for configuration, funding strategies, and recovery. Keep real exports, configs and reports outside the repository.
