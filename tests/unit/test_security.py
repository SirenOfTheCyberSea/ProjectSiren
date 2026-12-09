"""File safety, path containment, CSV injection protection, and hashing."""

from __future__ import annotations

from pathlib import Path

import pytest

from siren.security.files import (
    UnsafePathError,
    ensure_within,
    safe_filename,
    sanitize_csv_cell,
    sha256_bytes,
    sha512_bytes,
)


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("report 2024 final!.md", "report_2024_final_.md"),
        ("../../etc/passwd", "etc_passwd"),
        (".hidden", "hidden"),
        ("", "export"),
        ("///", "export"),
    ],
)
def test_safe_filename(raw: str, expected: str) -> None:
    assert safe_filename(raw) == expected


def test_safe_filename_never_contains_separators_or_dotdot() -> None:
    result = safe_filename("..\\..\\windows/system32")
    assert "/" not in result and "\\" not in result and ".." not in result


def test_safe_filename_length_limit() -> None:
    assert len(safe_filename("a" * 500)) == 120


def test_ensure_within_accepts_child_path(tmp_path: Path) -> None:
    child = tmp_path / "exports" / "file.csv"
    assert ensure_within(tmp_path, child) == child.resolve()


def test_ensure_within_blocks_traversal(tmp_path: Path) -> None:
    with pytest.raises(UnsafePathError):
        ensure_within(tmp_path, tmp_path / ".." / "outside.txt")


def test_ensure_within_blocks_absolute_path_outside(tmp_path: Path) -> None:
    with pytest.raises(UnsafePathError):
        ensure_within(tmp_path, Path("/etc/passwd"))


def test_ensure_within_blocks_symlink_escape(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    base = tmp_path / "base"
    base.mkdir()
    link = base / "link"
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(UnsafePathError):
        ensure_within(base, link / "secret.txt")


@pytest.mark.parametrize("payload", ["=HYPERLINK('http://x')", "+1+1", "-2+3", "@SUM(A1)", "\tcmd"])
def test_csv_formula_prefixes_are_neutralized(payload: str) -> None:
    cleaned = sanitize_csv_cell(payload)
    assert cleaned == "'" + payload


def test_csv_safe_values_pass_through() -> None:
    assert sanitize_csv_cell("plain text") == "plain text"
    assert sanitize_csv_cell(-5) == -5
    assert sanitize_csv_cell(None) is None


def test_sha256_known_vector() -> None:
    # Published test vector for the input "abc" (FIPS 180-2).
    assert sha256_bytes(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_sha512_known_vector() -> None:
    assert sha512_bytes(b"abc") == (
        "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a"
        "2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f"
    )


def test_hash_changes_when_one_byte_changes() -> None:
    assert sha256_bytes(b"evidence") != sha256_bytes(b"evidencE")
