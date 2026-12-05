"""Testy funkcji pomocniczych dashboardu (dashboard.py): bez laptopa Yoga, dpkg, iw i Tailscale."""

import subprocess
from unittest import mock

import pytest
from rich.text import Text

import dashboard as dash


@pytest.fixture(autouse=True)
def clean_host_cache():
    dash._host_check_cache.clear()
    yield
    dash._host_check_cache.clear()


# ── rysowanie ───────────────────────────────────────────────────────────────
@pytest.mark.parametrize(
    "pct, color",
    [(0, "green"), (39.9, "green"), (40, "yellow"), (74.9, "yellow"), (75, "bold red"), (100, "bold red")],
)
def test_threshold_color(pct, color):
    assert dash.threshold_color(pct) == color


def test_threshold_color_custom_limits():
    assert dash.threshold_color(50, low=60, high=90) == "green"
    assert dash.threshold_color(95, low=60, high=90) == "bold red"


def test_sparkline_scales_to_the_maximum():
    assert dash.sparkline([0, 4, 8]) == " " + dash.SPARK_CHARS[4] + dash.SPARK_CHARS[8]
    assert len(dash.sparkline([1, 2, 3, 4])) == 4


def test_sparkline_of_zeros_does_not_divide_by_zero():
    assert dash.sparkline([0, 0, 0]) == "   "


@pytest.mark.parametrize("pct, filled", [(0, 0), (50, 7), (99, 13), (100, 14)])
def test_bar_fills_proportionally(pct, filled):
    result = dash.bar(pct)
    assert result == "[" + "|" * filled + "-" * (14 - filled) + "]"


def test_bar_uses_custom_width_and_characters():
    assert dash.bar(50, width=4, filled_char="#", empty_char=".") == "[##..]"


def test_color_swatch_row_has_eight_blocks():
    row = dash.color_swatch_row()
    assert isinstance(row, Text)
    assert row.plain == "██" * 8


# ── polecenia systemowe (podmienione run) ───────────────────────────────────
def test_run_returns_stripped_output(monkeypatch):
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **k: "  hello\n")
    assert dash.run("anything") == "hello"


def test_run_swallows_errors(monkeypatch):
    def boom(*args, **kwargs):
        raise subprocess.CalledProcessError(1, "cmd")

    monkeypatch.setattr(subprocess, "check_output", boom)
    assert dash.run("anything") == ""


@pytest.mark.parametrize("output, expected", [("1432", "1432"), ("", "?")])
def test_get_pkg_count(monkeypatch, output, expected):
    monkeypatch.setattr(dash, "run", lambda cmd: output)
    assert dash.get_pkg_count() == expected


@pytest.mark.parametrize(
    "output, expected",
    [
        ("signal: -60 dBm", "80%"),
        ("signal: -30 dBm", "100%"),  # ograniczone do 100
        ("signal: -110 dBm", "0%"),  # ograniczone do 0
        ("signal: abc", "?"),
        ("", "down"),
        ("Not connected.", "down"),
    ],
)
def test_get_wifi_signal(monkeypatch, output, expected):
    monkeypatch.setattr(dash, "run", lambda cmd: output)
    assert dash.get_wifi_signal() == expected


# ── odczyty z /etc i /proc ──────────────────────────────────────────────────
def test_get_os_release_reads_pretty_name():
    data = 'NAME="Debian GNU/Linux"\nPRETTY_NAME="Debian GNU/Linux 12 (bookworm)"\nID=debian\n'
    with mock.patch("builtins.open", mock.mock_open(read_data=data)):
        assert dash.get_os_release() == "Debian GNU/Linux 12 (bookworm)"


def test_get_os_release_unknown_when_file_missing():
    with mock.patch("builtins.open", side_effect=FileNotFoundError):
        assert dash.get_os_release() == "Unknown"


def test_get_os_release_unknown_without_pretty_name():
    with mock.patch("builtins.open", mock.mock_open(read_data="ID=debian\n")):
        assert dash.get_os_release() == "Unknown"


def test_get_cpu_model_reads_first_model_name():
    data = "processor\t: 0\nmodel name\t: Intel(R) Core(TM) i5-1135G7\nmodel name\t: other\n"
    with mock.patch("builtins.open", mock.mock_open(read_data=data)):
        assert dash.get_cpu_model() == "Intel(R) Core(TM) i5-1135G7"


def test_get_cpu_model_unknown_when_missing_or_absent():
    with mock.patch("builtins.open", side_effect=FileNotFoundError):
        assert dash.get_cpu_model() == "Unknown CPU"
    with mock.patch("builtins.open", mock.mock_open(read_data="processor\t: 0\n")):
        assert dash.get_cpu_model() == "Unknown CPU"


# ── check_host: ping i cache ────────────────────────────────────────────────
PING_OK = "64 bytes from server: icmp_seq=1 ttl=64 time=12.7 ms"


def test_check_host_online(monkeypatch):
    monkeypatch.setattr(dash, "run", lambda cmd: PING_OK)
    assert dash.check_host("server") == ("online 13ms", "green")


def test_check_host_offline(monkeypatch):
    monkeypatch.setattr(dash, "run", lambda cmd: "")
    assert dash.check_host("server") == ("offline", "bold red")


def test_check_host_pings_the_requested_host(monkeypatch):
    seen = []
    monkeypatch.setattr(dash, "run", lambda cmd: seen.append(cmd) or PING_OK)
    dash.check_host(dash.ORANGEPI_HOST)
    assert dash.ORANGEPI_HOST in seen[0]


def test_check_host_caches_result_per_host(monkeypatch):
    calls = []
    monkeypatch.setattr(dash, "run", lambda cmd: calls.append(cmd) or PING_OK)
    dash.check_host("a")
    dash.check_host("a")
    dash.check_host("b")
    assert len(calls) == 2


def test_check_host_refreshes_after_cache_expires(monkeypatch):
    clock = {"now": 1000.0}
    monkeypatch.setattr(dash.time, "time", lambda: clock["now"])
    outputs = iter([PING_OK, ""])
    monkeypatch.setattr(dash, "run", lambda cmd: next(outputs))
    assert dash.check_host("a")[0] == "online 13ms"
    clock["now"] += 5
    assert dash.check_host("a")[0] == "online 13ms"  # nadal z cache
    clock["now"] += 10
    assert dash.check_host("a") == ("offline", "bold red")
