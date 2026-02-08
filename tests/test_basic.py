"""Tests for envdoctor check command."""

import json

from envdoctor.cli import check, main, parse_keys


def write_env(tmp_path, filename, content):
    p = tmp_path / filename
    p.write_text(content)
    return p


class TestParseKeys:
    def test_basic_keys(self, tmp_path):
        p = write_env(tmp_path, ".env", "FOO=bar\nBAZ=qux\n")
        assert parse_keys(p) == {"FOO", "BAZ"}

    def test_ignores_comments_and_blanks(self, tmp_path):
        p = write_env(tmp_path, ".env", "# comment\n\nFOO=bar\n\n# another\nBAZ=qux\n")
        assert parse_keys(p) == {"FOO", "BAZ"}

    def test_empty_value(self, tmp_path):
        p = write_env(tmp_path, ".env", "FOO=\nBAR=\n")
        assert parse_keys(p) == {"FOO", "BAR"}

    def test_key_with_spaces(self, tmp_path):
        p = write_env(tmp_path, ".env", " FOO = bar\n")
        assert parse_keys(p) == {"FOO"}

    def test_no_equals_sign(self, tmp_path):
        p = write_env(tmp_path, ".env", "FOO\n")
        assert parse_keys(p) == {"FOO"}


class TestCheck:
    def test_no_drift(self, tmp_path):
        env = write_env(tmp_path, ".env", "A=1\nB=2\n")
        example = write_env(tmp_path, ".env.example", "A=x\nB=y\n")
        result = check(env, example)
        assert result["missing_keys"] == []
        assert result["extra_keys"] == []

    def test_missing_keys(self, tmp_path):
        env = write_env(tmp_path, ".env", "A=1\n")
        example = write_env(tmp_path, ".env.example", "A=x\nB=y\nC=z\n")
        result = check(env, example)
        assert result["missing_keys"] == ["B", "C"]
        assert result["extra_keys"] == []

    def test_extra_keys(self, tmp_path):
        env = write_env(tmp_path, ".env", "A=1\nB=2\nC=3\n")
        example = write_env(tmp_path, ".env.example", "A=x\n")
        result = check(env, example)
        assert result["missing_keys"] == []
        assert result["extra_keys"] == ["B", "C"]

    def test_both_missing_and_extra(self, tmp_path):
        env = write_env(tmp_path, ".env", "A=1\nEXTRA=yes\n")
        example = write_env(tmp_path, ".env.example", "A=x\nMISSING=no\n")
        result = check(env, example)
        assert result["missing_keys"] == ["MISSING"]
        assert result["extra_keys"] == ["EXTRA"]


class TestCLI:
    def test_exit_0_no_drift(self, tmp_path, capsys):
        write_env(tmp_path, ".env", "A=1\n")
        write_env(tmp_path, ".env.example", "A=x\n")
        try:
            main(["check", "--env", str(tmp_path / ".env"), "--example", str(tmp_path / ".env.example")])
        except SystemExit as e:
            assert e.code == 0
        assert "No configuration drift" in capsys.readouterr().out

    def test_exit_1_missing_keys(self, tmp_path, capsys):
        write_env(tmp_path, ".env", "A=1\n")
        write_env(tmp_path, ".env.example", "A=x\nB=y\n")
        try:
            main(["check", "--env", str(tmp_path / ".env"), "--example", str(tmp_path / ".env.example")])
        except SystemExit as e:
            assert e.code == 1
        out = capsys.readouterr().out
        assert "Missing keys" in out
        assert "B" in out

    def test_exit_0_extra_only(self, tmp_path, capsys):
        write_env(tmp_path, ".env", "A=1\nEXTRA=yes\n")
        write_env(tmp_path, ".env.example", "A=x\n")
        try:
            main(["check", "--env", str(tmp_path / ".env"), "--example", str(tmp_path / ".env.example")])
        except SystemExit as e:
            assert e.code == 0
        assert "Extra keys" in capsys.readouterr().out

    def test_json_output(self, tmp_path, capsys):
        write_env(tmp_path, ".env", "A=1\n")
        write_env(tmp_path, ".env.example", "A=x\nB=y\n")
        try:
            main(["check", "--json", "--env", str(tmp_path / ".env"), "--example", str(tmp_path / ".env.example")])
        except SystemExit:
            pass
        data = json.loads(capsys.readouterr().out)
        assert data["missing_keys"] == ["B"]
        assert data["extra_keys"] == []

    def test_missing_env_file(self, tmp_path, capsys):
        write_env(tmp_path, ".env.example", "A=x\n")
        try:
            main(["check", "--env", str(tmp_path / ".env"), "--example", str(tmp_path / ".env.example")])
        except SystemExit as e:
            assert e.code == 2
        assert "not found" in capsys.readouterr().err
