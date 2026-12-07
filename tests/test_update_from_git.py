import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd, env=None):
    return subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, check=True)


def test_update_keeps_device_config_and_replaces_appimage_only_after_build(tmp_path):
    source = tmp_path / "source"
    origin = tmp_path / "origin.git"
    client = tmp_path / "client"
    source.mkdir()
    run("git", "init", "-b", "master", cwd=source)
    (source / "scripts").mkdir()
    (source / "config").mkdir()
    shutil.copy2(ROOT / "scripts" / "update_from_git.sh", source / "scripts")
    (source / "setup.sh").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    (source / "setup.sh").chmod(0o755)
    build = source / "scripts" / "build_appimage.sh"
    build.write_text(
        '#!/bin/sh\nmkdir -p dist\nprintf "new build" > "dist/OMNILink-${VERSION}-x86_64.AppImage"\n',
        encoding="utf-8",
    )
    build.chmod(0o755)
    (source / "config" / "settings.json").write_text('{"device":"original"}\n', encoding="utf-8")
    env = os.environ.copy()
    env.update(
        GIT_AUTHOR_NAME="OMNILink Test",
        GIT_AUTHOR_EMAIL="test@example.invalid",
        GIT_COMMITTER_NAME="OMNILink Test",
        GIT_COMMITTER_EMAIL="test@example.invalid",
    )
    run("git", "add", ".", cwd=source, env=env)
    run("git", "commit", "-m", "initial", cwd=source, env=env)
    run("git", "init", "--bare", str(origin), cwd=tmp_path)
    run("git", "remote", "add", "origin", str(origin), cwd=source)
    run("git", "push", "-u", "origin", "master", cwd=source)
    run("git", "tag", "loadguard-test", cwd=source)
    run("git", "push", "origin", "loadguard-test", cwd=source)
    run(
        "git",
        "clone",
        "--depth",
        "1",
        "--branch",
        "loadguard-test",
        origin.as_uri(),
        str(client),
        cwd=tmp_path,
    )

    (source / "release.txt").write_text("next release\n", encoding="utf-8")
    run("git", "add", ".", cwd=source, env=env)
    run("git", "commit", "-m", "next release", cwd=source, env=env)
    run("git", "push", cwd=source)

    target = tmp_path / "Desktop" / "OMNILInk.AppImage"
    target.parent.mkdir()
    target.write_text("old build", encoding="utf-8")
    env.update(HOME=str(tmp_path), OMNILINK_APPIMAGE_TARGET=str(target))
    run("bash", "scripts/update_from_git.sh", cwd=client, env=env)

    assert target.read_text(encoding="utf-8") == "new build"
    assert target.with_name(target.name + ".previous").read_text(encoding="utf-8") == "old build"
    assert (tmp_path / ".config" / "omnilink" / "settings.json").read_text(
        encoding="utf-8"
    ) == '{"device":"original"}\n'
    assert (client / "release.txt").read_text(encoding="utf-8") == "next release\n"

    (client / "setup.sh").write_text("local edit\n", encoding="utf-8")
    refused = subprocess.run(
        ["bash", "scripts/update_from_git.sh"], cwd=client, env=env, text=True, capture_output=True
    )
    assert refused.returncode == 2
    assert "Local source changes" in refused.stderr
    assert target.read_text(encoding="utf-8") == "new build"

    run("git", "restore", "setup.sh", cwd=client)
    build.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    run("git", "add", ".", cwd=source, env=env)
    run("git", "commit", "-m", "broken build", cwd=source, env=env)
    run("git", "push", cwd=source)
    failed = subprocess.run(
        ["bash", "scripts/update_from_git.sh"], cwd=client, env=env, text=True, capture_output=True
    )
    assert failed.returncode != 0
    assert target.read_text(encoding="utf-8") == "new build"
