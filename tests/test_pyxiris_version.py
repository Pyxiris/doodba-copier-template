import os
from pathlib import Path

import pytest
from plumbum import ProcessExecutionError
from plumbum.cmd import invoke

import migrations


@pytest.mark.parametrize(
    ("version_from", "version_to", "local_version", "expected"),
    (
        ("v10.3.0", "v10.3.0+px0.0", "px0.0", True),
        ("v10.4.0", "v10.4.0+px0.0", "px0.0", True),
        ("v10.3.0+px0.0", "v10.4.0+px0.0", "px0.0", False),
        ("v10.3.0+px0.0", "v10.4.0+px0.1", "px0.0", False),
        ("v10.3.0+px0.0", "v10.4.0+px0.1", "px0.1", True),
        ("v10.4.0", "v10.4.0+px0.1", "px0.0", True),
        ("v10.4.0", "v10.4.0+px0.1", "px0.1", True),
        ("v10.3.0", "v10.4.0", "px0.0", False),
        ("v10.3.0+px0.0", "v10.3.0+px0.1", "px0.1", True),
    ),
)
def test_crosses_px_version(version_from, version_to, local_version, expected):
    assert (
        migrations.crosses_px_version(local_version, version_from, version_to)
        is expected
    )


def test_pyxiris_migration_runs_only_when_local_version_is_crossed(tmp_path):
    command = (
        f"--search-root={Path(__file__).parent.parent}",
        "--collection=migrations",
        "pyxiris-migration",
        "--px-version=px0.0",
        "--migration=missing-migration",
        str(tmp_path),
        ".copier-answers.yml",
    )

    skipped_env = os.environ.copy()
    skipped_env["VERSION_FROM"] = "v10.3.0+px0.0"
    skipped_env["VERSION_TO"] = "v10.4.0+px0.0"
    invoke[command].with_env(**skipped_env)()

    ran_env = os.environ.copy()
    ran_env["VERSION_FROM"] = "v10.4.0"
    ran_env["VERSION_TO"] = "v10.4.0+px0.0"
    with pytest.raises(ProcessExecutionError):
        invoke[command].with_env(**ran_env)()
