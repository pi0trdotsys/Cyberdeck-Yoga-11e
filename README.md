<div align="center">

# Cyberdeck Yoga 11e

**Gives an old Lenovo Yoga 11e a second life as an always-on terminal with a live system dashboard.**

🇬🇧 English · [🇵🇱 Polski](README.pl.md)

[![CI](https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e/actions/workflows/ci.yml)
![Debian 13](https://img.shields.io/badge/Debian-13-A81D33?logo=debian&logoColor=white)
![Python 3](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/github/license/pi0trdotsys/Cyberdeck-Yoga-11e)](LICENSE)

[Install](#getting-started) · [Report a problem](https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e/issues)

</div>

This ten-year-old laptop is too weak for a modern desktop, but more than good enough for a beautiful terminal full of information. It starts straight into a full-screen dashboard on `tty1`: no login prompt, no X11, no Wayland, no desktop environment. Just `tmux` and Python.

For a Raspberry Pi with a small touchscreen there is a sibling project, [Cyberdeck-RPi-4](https://github.com/pi0trdotsys/Cyberdeck-RPi-4).

## Screenshots

<p align="center">
  <img src="docs/dashboard-render.png" alt="Dashboard with a Debian logo and system details, a monitor with CPU, memory, battery and disk bars, top processes, shortcuts, quick commands and recent commands" width="100%"><br>
  <sub>The dashboard on the Yoga 11e, seen over SSH. Network speed and the state of other machines were added after this picture</sub>
</p>

## Features

- **The whole machine on one screen:** system, kernel, uptime, packages, processor, memory, disk and battery, refreshed every 2 seconds.
- **Colours that mean something.** Values go from green through yellow to red as they reach their limits.
- **Network speed** in both directions and the Wi-Fi signal.
- **Your other machines.** The dashboard pings two computers in your Tailscale network and shows whether they answer.
- **Top processes** by processor use.
- **Handy panels** with quick commands and the last commands from your shell.
- **Room for real work.** Open another `tmux` window next to the dashboard. The session survives a dropped SSH connection.
- **Automatic login only on `tty1`.** The other consoles (`Alt`+`F2` to `F6`) stay normal.

## Getting started

### Install

You need Debian 13 without a graphical desktop. Run this in the console as your normal user:

```bash
sudo apt install -y git python3-rich python3-psutil tmux figlet cmatrix curl iw
git clone https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e.git
cd Cyberdeck-Yoga-11e

# dashboard and tmux
mkdir -p ~/.config/dashboard ~/.config/tmux
cp dashboard.py ~/.config/dashboard/
cp tmux.conf boot.sh session.sh ~/.config/tmux/
chmod +x ~/.config/dashboard/dashboard.py ~/.config/tmux/*.sh
echo "source-file ~/.config/tmux/tmux.conf" >> ~/.tmux.conf
cat profile-snippet.sh >> ~/.bash_profile

# automatic login on tty1, with your user name
sudo mkdir -p /etc/systemd/system/getty@tty1.service.d
sed "s/--autologin piotr/--autologin $USER/" getty-override.conf \
  | sudo tee /etc/systemd/system/getty@tty1.service.d/override.conf
sudo systemctl daemon-reload
sudo systemctl restart getty@tty1
```

If your shell is zsh, add `profile-snippet.sh` to `~/.zprofile` instead.

> [!WARNING]
> With automatic login, anyone who opens the laptop gets your shell. Keep it in a safe place.

### Make it yours

These values are written directly in `dashboard.py`:

| What | Where |
|---|---|
| other machines to watch | `THINKCENTRE_HOST` and `ORANGEPI_HOST`, names from `tailscale status` |
| Wi-Fi card | `wlp1s0` in `get_wifi_signal()` |
| laptop model and panel title | `build_info_panel()` |

The battery field in the tmux bar needs the [tmux-battery](https://github.com/tmux-plugins/tmux-battery) plugin. Without it, remove `#{battery_percentage}` from `status-right` in `tmux.conf`.

### Update

```bash
git pull
cp dashboard.py ~/.config/dashboard/
```

Then press `Ctrl-C` in the dashboard window and start it again with `python3 ~/.config/dashboard/dashboard.py`.

## Usage

| Keys | Action |
|---|---|
| `Ctrl-b c` | new tmux window for work |
| `Ctrl-b n` / `Ctrl-b p` | next / previous window |
| `Ctrl-b h` `j` `k` `l` | move between panes |
| `Ctrl-b r` | reload the tmux settings |
| `Ctrl-C` | close the dashboard |

The shortcuts with `Super` in the SHORTCUTS panel are only a plan. They are not connected to any keys yet.

## Hardware

| Part | Model |
|---|---|
| Laptop | Lenovo Yoga 11e (20DU) |
| Processor | Intel Celeron N2940 (Bay Trail, 4 cores), 1.83 GHz |
| Memory | 4 GB |
| Storage | eMMC |
| Wi-Fi | Intel Wireless 7260 (`iwlwifi`) |

Laptops with Bay Trail processors have a reputation for being difficult under Linux. On Debian 13 only these things needed attention:

- `iw` is in `/usr/sbin`, which is not in a normal user's `$PATH`, so call it with the full path.
- The firmware for the Wi-Fi card is already in the Debian installer (`non-free-firmware`).
- Let NetworkManager handle both the cable and Wi-Fi (`managed=true`). Otherwise DNS breaks when you switch between them.

## Architecture

```
      Yoga 11e (tty1)
             |
        tmux session
             |
        dashboard.py
             |
      Tailscale network
        /         \
    server     orangepipc2
```

## Privacy

The dashboard works on the laptop only and sends nothing out, apart from a ping to the two machines you choose. It shows the last six lines of `~/.bash_history` on the screen, so other people nearby can read them.

## Tech stack

- Debian 13, console only
- Python 3 with [`rich`](https://github.com/Textualize/rich) and `psutil`
- tmux and systemd
- Tailscale for the connection to other machines

## Development

```bash
pip install rich psutil pytest
python -m pytest -q
```

[CI](.github/workflows/ci.yml) compiles the Python files, runs the tests and checks the syntax of the shell scripts.

## Project status

Finished and stable, with little activity. The `Super` shortcuts are planned but not built.

## License

[MIT](LICENSE)
