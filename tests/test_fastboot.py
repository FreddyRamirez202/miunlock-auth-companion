"""Tests for termux_miunlock.fastboot (Qualcomm/MTK parsing & safe subprocess execution)."""

from __future__ import annotations

import os
import stat
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from termux_miunlock.fastboot import (
    FastbootError,
    flash_unlock_token,
    parse_product_output,
    parse_token_output,
)


class TestParseProductOutput:
    def test_parses_standard_stderr_and_bootloader_prefix(self) -> None:
        out1 = "product: fuxi\nFinished. Total time: 0.002s\n"
        out2 = "(bootloader) product: marble\nOKAY [ 0.001s]\n"
        assert parse_product_output(out1) == "fuxi"
        assert parse_product_output(out2) == "marble"

    def test_returns_none_when_missing(self) -> None:
        assert parse_product_output("") is None
        assert parse_product_output("Finished. Total time: 0.001s") is None


class TestParseTokenOutput:
    def test_qualcomm_single_line_token(self) -> None:
        out = "token: VQEBAAAB1234567890abcdef\nFinished. Total time: 0.003s\n"
        assert parse_token_output(out) == "VQEBAAAB1234567890abcdef"

    def test_mediatek_two_line_concatenation(self) -> None:
        out = (
            "(bootloader) token: AAAABBBBCCCC1111\n"
            "(bootloader) token: DDDDEEEEFFFF2222\n"
            "OKAY [  0.012s]\n"
        )
        assert parse_token_output(out) == "AAAABBBBCCCC1111DDDDEEEEFFFF2222"

    def test_mediatek_three_line_concatenation(self) -> None:
        out = (
            "(bootloader) token: PART1_AAAA\n"
            "(bootloader) token: PART2_BBBB\n"
            "(bootloader) token: PART3_CCCC\n"
            "Finished. Total time: 0.015s\n"
        )
        assert parse_token_output(out) == "PART1_AAAAPART2_BBBBPART3_CCCC"

    def test_returns_none_when_absent(self) -> None:
        assert parse_token_output("") is None
        assert parse_token_output("FAILED (remote: unknown command)") is None


class TestFlashUnlockToken:
    def test_uses_shell_false_list_args_and_wipes_token_file(self) -> None:
        captured_calls = []
        observed_token_path: Path | None = None

        def fake_run(cmd, **kwargs):
            nonlocal observed_token_path
            captured_calls.append((cmd, kwargs))
            if cmd[1] == "stage":
                observed_token_path = Path(cmd[2])
                assert observed_token_path.exists()
                assert observed_token_path.read_bytes() == bytes.fromhex("deadbeefcafebabe")
                assert stat.S_IMODE(os.stat(observed_token_path).st_mode) == 0o600
            return subprocess.CompletedProcess(
                args=cmd, returncode=0, stdout="", stderr="OKAY [ 0.010s]"
            )

        with patch("termux_miunlock.fastboot.subprocess.run", side_effect=fake_run):
            stage_out, unlock_out = flash_unlock_token(
                "deadbeefcafebabe", binary="/usr/bin/fastboot"
            )

        assert stage_out == "OKAY [ 0.010s]"
        assert unlock_out == "OKAY [ 0.010s]"
        assert len(captured_calls) == 2

        stage_cmd, stage_kwargs = captured_calls[0]
        unlock_cmd, unlock_kwargs = captured_calls[1]
        assert isinstance(stage_cmd, list)
        assert stage_cmd[0] == "/usr/bin/fastboot"
        assert stage_cmd[1] == "stage"
        assert stage_kwargs["shell"] is False

        assert unlock_cmd == ["/usr/bin/fastboot", "oem", "unlock"]
        assert unlock_kwargs["shell"] is False

        assert observed_token_path is not None
        assert not observed_token_path.exists()
        assert not observed_token_path.parent.exists()

    def test_wipes_token_file_even_when_stage_fails(self) -> None:
        observed_token_path: Path | None = None

        def fake_run(cmd, **kwargs):
            nonlocal observed_token_path
            observed_token_path = Path(cmd[2])
            assert observed_token_path.exists()
            return subprocess.CompletedProcess(
                args=cmd, returncode=1, stdout="", stderr="FAILED (remote: token verify failed)"
            )

        with patch("termux_miunlock.fastboot.subprocess.run", side_effect=fake_run):
            with pytest.raises(FastbootError, match="fastboot stage"):
                flash_unlock_token("deadbeef", binary="/usr/bin/fastboot")

        assert observed_token_path is not None
        assert not observed_token_path.exists()
        assert not observed_token_path.parent.exists()
