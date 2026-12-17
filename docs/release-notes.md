# Stockfolio 0.1.15

Track portfolios and investment research locally, with manual portfolios, brokerage connections, watchlists, charts, a portfolio journal, and optional sync to storage you control.

This first GitHub release includes patched dependencies, aligned Tauri packages, and downloads for Windows, macOS, and Linux. See [CHANGELOG.md](https://github.com/MTGMAD/StockFilo/blob/v0.1.15/CHANGELOG.md) for the release highlights.

## Downloads

| System | Architecture | Package |
| --- | --- | --- |
| Windows | Intel/AMD 64-bit | EXE installer (recommended) or MSI |
| macOS | Apple Silicon and Intel | Universal DMG |
| Debian/Ubuntu | Intel/AMD 64-bit | DEB |
| Fedora/RHEL | Intel/AMD 64-bit | RPM |
| Linux | Intel/AMD 64-bit | AppImage, Snap, or Flatpak |

Download the appropriate package from this release's assets. `SHA256SUMS` contains checksums for all eight packages.

## Installation

- **Windows:** run the EXE or MSI installer. These installers are unsigned; Windows may show an unknown-publisher warning. WebView2 is required; the installer handles setup when needed.
- **macOS:** open the DMG and drag Stockfolio to Applications. The application is unsigned and not notarized. macOS may require you to allow it in **System Settings → Privacy & Security → Open Anyway** after the first launch attempt.
- **Debian/Ubuntu:** run `sudo apt install ./<downloaded-file>.deb`.
- **Fedora:** run `sudo dnf install ./<downloaded-file>.rpm`.
- **AppImage:** make it executable with `chmod +x <downloaded-file>.AppImage`, then launch it. A compatible Linux environment and its required runtime libraries are needed.
- **Snap:** run `sudo snap install --dangerous ./<downloaded-file>.snap`. For access to the system credential manager, run `sudo snap connect stockfolio:password-manager-service`.
- **Flatpak:** ensure Flathub is configured, then run `flatpak install --user ./<downloaded-file>.flatpak`. Start it with `flatpak run com.stockfolio.app`.

The Snap and Flatpak downloads are standalone packages distributed here. They are not listings in the Snap Store or Flathub, and this release does not configure automatic application updates.

## Existing data

Back up your database before upgrading. Snap and Flatpak have separate application storage and credential namespaces from native installations. Switching package formats does not automatically migrate your portfolios or saved credentials. Credentials must be configured on each machine.

The browser interface runs against the local backend included with the desktop application.
