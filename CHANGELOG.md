# Changelog

## 0.1.15

- First GitHub release with Windows EXE/MSI installers, a universal macOS DMG, and Linux DEB, RPM, AppImage, Snap, and Flatpak packages.
- Patched cookie handling, JSON deserialization, and URL parsing dependencies before release; replaced yanked dependency versions in the Rust lockfile.
- Release automation checks package versions, runs backend tests and dependency audits, and requires all eight packages before assembling a draft with SHA-256 checksums.
- Align the JavaScript Tauri API and plugins with the Rust backend so platform installers can build.

## 0.1.14

- Snap packaging with its own application storage and credential namespace.
- SQLite and spreadsheet dependency updates addressing known vulnerabilities.
- Earnings-call calendar invites opened through the desktop's default handler in Snap.

## 0.1.13

- Give account names more room in the sidebar by moving connection and account-type labels into a tooltip.

## 0.1.12

- Preserve account history from both devices during sync and restore history lost to earlier syncs.
- Show gains for accounts older than the available brokerage history.
- Save daily values for manual portfolios.
