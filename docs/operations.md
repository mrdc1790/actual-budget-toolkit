# Operations

## What each tool handles

| Input | Tool | Output and scope |
| --- | --- | --- |
| Portable budget ZIP | `review.cjs` | Budget checks from an isolated local import using the pinned Actual API. The input ZIP stays unchanged. |
| Closed Desktop budget, server profile, and supporting files | `backup.py` | Dated age-encrypted archive and SHA-256 sidecar in the configured destination. |
| Backup configuration | `backup-task.ps1` | Disabled Windows Task Scheduler XML for inspection. |

Actual handles client storage, synchronization, and its built-in backups. The toolkit adds offline review and an encrypted copy workflow. See [Actual's backup guide](https://actualbudget.org/docs/backup-restore/backup/) and [API documentation](https://actualbudget.org/docs/api/).

## Read-only review and safe rehearsal

Use a recent **Settings → Data → Export data** ZIP. The pinned Actual API is 26.12.0. Test upgrades against disposable imports and check that expense groups and integer cent amounts still match. This toolkit reads month balances. Graphical and note automations vary by release, and a portable export alone does not recover server credentials.

The review discovers categories dynamically and reports three separate checks: To Budget, negative category balances, and remaining funding on readable graphical automation targets. A zero To Budget means cash is assigned; it does not mean category balances are nonnegative or automation targets are fully funded. Categories without readable graphical rules are not counted as funded goals.

Test any proposed automation against an isolated import. Record baseline transactions, accounts, rules, schedules and existing allocations. Change only that copy and check projections for a funded month, rollover, repeated application, and insufficient cash. Template overwrite can replace existing allocations. Verify the approved changes and create a post-change export.

| Strategy | Example |
| --- | --- |
| Refill | Bring bike supplies back to a $40 monthly cap |
| Accumulation | Add $20 each month for future repairs |
| Contribution | Set aside a fixed $35 monthly bill payment |
| Pet supplies / veterinary reserve | Refill food and litter to a monthly cap; accumulate a fixed monthly amount for irregular vet care |
| Target by date | Save $180 for a confirmed September renewal |
| Manual | Assign cash to one-off purchases as needed |

## Back up and recover

Install [age](https://github.com/FiloSottile/age/releases) on both computers. Use `age-keygen -o recovery-key.txt` in a private location. Save the identity independently of the source PC and backup account, using a password manager or encrypted offline storage. Put only the public output of `age-keygen -y recovery-key.txt` in a private copy of the config. The job reads only the recipient. Configure an existing destination and explicit sources. On Windows leave `requireClosed` enabled for Desktop profiles. Use a private directory for financial documents and outputs.

Run `python backup.py path/to/config.json` with Actual Desktop closed. Compare the archive hash at the cloud provider when available. The mounted copy check can succeed ahead of cloud upload. Keep older archive and checksum pairs. Ignore partial files and archives without a sidecar. Generate optional disabled weekly XML with `backup-task.ps1 -Config path/to/config.json -Xml path/to/preview.xml`. Before enabling, confirm Python and age are available to the logged-in user, the mount is active, and Desktop is closed at that time. Check Last Run Result and the date of the latest complete pair. The task does not send alerts.

On a replacement PC, download the archive and sidecar, run `Get-FileHash -Algorithm SHA256 ARCHIVE` and compare the digest. Run `age -d -i recovery-key.txt -o recovered.tar.gz ARCHIVE` and extract in a private folder. Use a fresh Actual profile to import a portable budget export. To recover from cold Desktop files, quit the app, preserve any existing profile, restore the budget and server profile in the active locations, and then verify the matching release opens the budget. Confirm health, security, and account links before resuming. Some sign-ins may require reauthentication.

For a disconnected copy, copy the archive and sidecar to an external drive. Compute SHA-256 from that drive, compare with the sidecar, eject, and disconnect.

Periodically rehearse recovery from the copy you would actually use after losing the host. Retrieve the identity independently, verify and decrypt the archive, then open the budget in an isolated Actual profile. Compare the latest expected transactions, balances, and saved rules with the snapshot. If you also back up sync-server data, start a compatible disposable local server with the restored data and check that a fresh client can authenticate, download, and open the expected budget. Keep the recovered copy disconnected from the production sync server during the drill. Record which checks passed and remove the temporary decrypted files afterward.

## Windows loopback server

With Actual Desktop open, check the configured local URL and query its `/health` endpoint. Check the listener with `Get-NetTCPConnection` and run `netsh interface ipv4 show excludedportrange protocol=tcp` and the IPv6 equivalent. If Windows reserves the port, close Desktop, back up the profile and budget folders, and verify the copied files. Choose a free loopback port. For releases with a built-in server, update the configured built-in port and stored server URL together, preserve authentication settings, then relaunch and verify health, security, and account links.
