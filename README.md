# Actual Budget Toolkit

An independent companion toolkit for [Actual Budget](https://github.com/actualbudget/actual). Review a portable budget export offline and create dated, encrypted recovery points from a closed Actual Desktop installation.

- `review.cjs` imports a ZIP into a temporary offline Actual API directory and reports allocation, spending, and balance in integer cents.
- `backup.py` streams source files through age, checks that the source inventory stayed stable, and verifies the staged destination by SHA-256. Each run has a unique name. A recovery point consists of the archive and its checksum sidecar.
- `backup-task.ps1` writes a disabled weekly Windows Task Scheduler XML definition for review. Task registration and operation of an Actual server are separate steps.
- `tests` creates fictional budgets and recovery files at runtime.

Use Node.js 22 or later and Python 3.12 or later. Install [age](https://github.com/FiloSottile/age) and age-keygen for backup and recovery.

The pinned Actual API depends on a native SQLite add-on. For a fresh install on Windows, install the Visual Studio C++ build workload if `npm ci` needs to compile it. See the [node-gyp Windows prerequisites](https://github.com/nodejs/node-gyp#on-windows).

```powershell
npm ci
npm test
npm run review -- path/to/export.zip 2026-01
python tests/verify_backup.py
```

See [Operations](docs/operations.md) for configuration, funding strategies, and recovery. Keep real exports, configs and reports outside the repository.

## License

The toolkit source is licensed under the [MIT License](LICENSE). Actual Budget and age are maintained by their respective upstream projects and have their own licenses.

This repository distributes toolkit source only. Before distributing an installer, container, or archive that includes dependencies, review the licenses and notices for the exact contents. The pinned Actual API pulls in HyperFormula 3.5.0 through `@actual-app/core`. HyperFormula is available under GPLv3 or a separate proprietary license.
