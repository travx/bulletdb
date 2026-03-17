"""Tests for the BulletDB CLI."""

import json
from unittest.mock import patch
import pytest
from bulletdb.cli import build_parser, main


def run_cli(*args):
    """Run the CLI with the given args, returning captured stdout."""
    import io
    import sys

    parser = build_parser()
    parsed = parser.parse_args(list(args))
    captured = io.StringIO()
    with patch("sys.stdout", captured):
        parsed.func(parsed)
    return captured.getvalue()


class TestCLISearch:
    def test_search_all_returns_output(self):
        out = run_cli("search")
        assert len(out) > 0

    def test_search_by_caliber(self):
        out = run_cli("search", "--caliber", "6.5mm")
        assert "6.5mm" in out

    def test_search_by_manufacturer(self):
        out = run_cli("search", "--manufacturer", "Sierra")
        assert "Sierra" in out

    def test_search_json_output(self):
        out = run_cli("search", "--caliber", ".308", "--json")
        data = json.loads(out)
        assert isinstance(data, list)
        assert len(data) > 0
        assert "bc_g1" in data[0]

    def test_search_no_match(self):
        out = run_cli("search", "--manufacturer", "NoSuchBulletMaker99")
        assert "No bullets matched" in out

    def test_search_by_bc_range(self):
        out = run_cli("search", "--min-bc-g1", "0.6")
        assert len(out.strip().splitlines()) > 2


class TestCLIGet:
    def test_get_valid_id(self):
        out = run_cli("get", "15")
        assert "Sierra" in out
        assert "175" in out

    def test_get_invalid_id_exits(self):
        with pytest.raises(SystemExit):
            run_cli("get", "999999")

    def test_get_json_output(self):
        out = run_cli("get", "15", "--json")
        data = json.loads(out)
        assert data["id"] == 15
        assert data["manufacturer"] == "Sierra"


class TestCLITop:
    def test_top_g1_default(self):
        out = run_cli("top")
        assert len(out.strip().splitlines()) > 5

    def test_top_g7(self):
        out = run_cli("top", "--model", "g7")
        assert "G7=" in out

    def test_top_with_caliber(self):
        out = run_cli("top", "--caliber", ".308")
        assert ".308" in out

    def test_top_n_results(self):
        out = run_cli("top", "-n", "3")
        # header + separator + 3 data rows + empty line = 6+ lines
        lines = [l for l in out.strip().splitlines() if l.strip()]
        assert len(lines) >= 3

    def test_top_json(self):
        out = run_cli("top", "--json", "-n", "5")
        data = json.loads(out)
        assert len(data) == 5


class TestCLIList:
    def test_list_summary(self):
        out = run_cli("list")
        assert "Total bullets" in out
        assert "Manufacturers" in out
        assert "Calibers" in out

    def test_list_calibers(self):
        out = run_cli("list", "--calibers")
        lines = out.strip().splitlines()
        assert len(lines) > 3

    def test_list_manufacturers(self):
        out = run_cli("list", "--manufacturers")
        assert "Sierra" in out
        assert "Hornady" in out
        assert "Berger" in out
