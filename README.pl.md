<div align="center">

# Cyberdeck Yoga 11e

**Daje staremu Lenovo Yoga 11e drugie życie jako stale włączony terminal z podglądem systemu na żywo.**

[🇬🇧 English](README.md) · 🇵🇱 Polski

[![CI](https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e/actions/workflows/ci.yml)
![Debian 13](https://img.shields.io/badge/Debian-13-A81D33?logo=debian&logoColor=white)
![Python 3](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
[![Licencja](https://img.shields.io/github/license/pi0trdotsys/Cyberdeck-Yoga-11e)](LICENSE)

[Instalacja](#jak-zacząć) · [Zgłoś problem](https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e/issues)

</div>

Ten dziesięcioletni laptop jest za słaby na współczesny pulpit, ale w zupełności wystarcza na ładny terminal pełen informacji. Uruchamia się prosto w pełnoekranowy dashboard na `tty1`: bez logowania, bez X11, bez Waylanda i bez środowiska graficznego. Tylko `tmux` i Python.

Dla Raspberry Pi z małym ekranem dotykowym jest bliźniaczy projekt, [Cyberdeck-RPi-4](https://github.com/pi0trdotsys/Cyberdeck-RPi-4).

## Zrzuty ekranu

<p align="center">
  <img src="docs/dashboard-render.png" alt="Dashboard z logo Debiana i danymi systemu, monitorem z paskami procesora, pamięci, baterii i dysku, procesami, skrótami, szybkimi komendami i ostatnimi komendami" width="100%"><br>
  <sub>Dashboard na Yodze 11e, oglądany przez SSH. Prędkość sieci i stan innych maszyn doszły po zrobieniu tego zrzutu</sub>
</p>

## Funkcje

- **Cała maszyna na jednym ekranie:** system, jądro, czas pracy, pakiety, procesor, pamięć, dysk i bateria, odświeżane co 2 sekundy.
- **Kolory, które coś znaczą.** Wartości przechodzą od zieleni przez żółty do czerwieni, gdy zbliżają się do limitu.
- **Prędkość sieci** w obie strony i sygnał Wi-Fi.
- **Inne maszyny.** Dashboard sprawdza pingiem dwa komputery w Twojej sieci Tailscale i pokazuje, czy odpowiadają.
- **Najcięższe procesy** według użycia procesora.
- **Podręczne panele** z szybkimi komendami i ostatnimi komendami z powłoki.
- **Miejsce na prawdziwą pracę.** Obok dashboardu otworzysz kolejne okno `tmux`. Sesja przetrwa zerwane połączenie SSH.
- **Automatyczne logowanie tylko na `tty1`.** Pozostałe konsole (`Alt`+`F2` do `F6`) działają normalnie.

## Jak zacząć

### Instalacja

Potrzebujesz Debiana 13 bez środowiska graficznego. Uruchom to w konsoli jako zwykły użytkownik:

```bash
sudo apt install -y git python3-rich python3-psutil tmux figlet cmatrix curl iw
git clone https://github.com/pi0trdotsys/Cyberdeck-Yoga-11e.git
cd Cyberdeck-Yoga-11e

# dashboard i tmux
mkdir -p ~/.config/dashboard ~/.config/tmux
cp dashboard.py ~/.config/dashboard/
cp tmux.conf boot.sh session.sh ~/.config/tmux/
chmod +x ~/.config/dashboard/dashboard.py ~/.config/tmux/*.sh
echo "source-file ~/.config/tmux/tmux.conf" >> ~/.tmux.conf
cat profile-snippet.sh >> ~/.bash_profile

# automatyczne logowanie na tty1, z Twoją nazwą użytkownika
sudo mkdir -p /etc/systemd/system/getty@tty1.service.d
sed "s/--autologin piotr/--autologin $USER/" getty-override.conf \
  | sudo tee /etc/systemd/system/getty@tty1.service.d/override.conf
sudo systemctl daemon-reload
sudo systemctl restart getty@tty1
```

Jeśli Twoją powłoką jest zsh, dopisz `profile-snippet.sh` do `~/.zprofile`.

> [!WARNING]
> Przy automatycznym logowaniu każdy, kto otworzy laptopa, dostaje Twoją powłokę. Trzymaj go w bezpiecznym miejscu.

### Dopasowanie do siebie

Te wartości są wpisane wprost w `dashboard.py`:

| Co | Gdzie |
|---|---|
| obserwowane maszyny | `THINKCENTRE_HOST` i `ORANGEPI_HOST`, nazwy z `tailscale status` |
| karta Wi-Fi | `wlp1s0` w `get_wifi_signal()` |
| model laptopa i tytuł panelu | `build_info_panel()` |

Pole baterii na pasku tmux wymaga wtyczki [tmux-battery](https://github.com/tmux-plugins/tmux-battery). Bez niej usuń `#{battery_percentage}` ze `status-right` w `tmux.conf`.

### Aktualizacja

```bash
git pull
cp dashboard.py ~/.config/dashboard/
```

Potem naciśnij `Ctrl-C` w oknie dashboardu i uruchom go ponownie: `python3 ~/.config/dashboard/dashboard.py`.

## Obsługa

| Klawisze | Działanie |
|---|---|
| `Ctrl-b c` | nowe okno tmux do pracy |
| `Ctrl-b n` / `Ctrl-b p` | następne / poprzednie okno |
| `Ctrl-b h` `j` `k` `l` | przechodzenie między panelami |
| `Ctrl-b r` | ponowne wczytanie ustawień tmux |
| `Ctrl-C` | zamknięcie dashboardu |

Skróty z `Super` w panelu SHORTCUTS to na razie plan. Nie są jeszcze podpięte pod żadne klawisze.

## Sprzęt

| Część | Model |
|---|---|
| Laptop | Lenovo Yoga 11e (20DU) |
| Procesor | Intel Celeron N2940 (Bay Trail, 4 rdzenie), 1,83 GHz |
| Pamięć | 4 GB |
| Dysk | eMMC |
| Wi-Fi | Intel Wireless 7260 (`iwlwifi`) |

Laptopy z procesorami Bay Trail mają opinię trudnych pod Linuksem. Na Debianie 13 uwagi wymagały tylko te rzeczy:

- `iw` jest w `/usr/sbin`, którego zwykły użytkownik nie ma w `$PATH`, więc wywołuj go pełną ścieżką.
- Firmware karty Wi-Fi jest już w instalatorze Debiana (`non-free-firmware`).
- Kabel i Wi-Fi oddaj NetworkManagerowi (`managed=true`). Inaczej DNS psuje się przy przełączaniu między nimi.

## Architektura

```
      Yoga 11e (tty1)
             |
        sesja tmux
             |
        dashboard.py
             |
       sieć Tailscale
        /         \
    server     orangepipc2
```

## Prywatność

Dashboard działa tylko na laptopie i niczego nie wysyła, poza pingiem do dwóch wybranych przez Ciebie maszyn. Pokazuje na ekranie sześć ostatnich wierszy z `~/.bash_history`, więc osoby obok mogą je przeczytać.

## Technologie

- Debian 13, sama konsola
- Python 3 z [`rich`](https://github.com/Textualize/rich) i `psutil`
- tmux i systemd
- Tailscale do połączenia z innymi maszynami

## Dla deweloperów

```bash
pip install rich psutil pytest
python -m pytest -q
```

[CI](.github/workflows/ci.yml) kompiluje pliki Pythona, uruchamia testy i sprawdza składnię skryptów powłoki.

## Status projektu

Skończony i stabilny, z niewielką aktywnością. Skróty z `Super` są planowane, ale jeszcze nie działają.

## Licencja

[MIT](LICENSE)
