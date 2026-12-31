"""Tests for the File Organiser agent — filesystem scanning with tmpdir fixtures.

Verifies all 8 finding types:
1. Similar folders
2. Misplaced files
3. Stale files
4. Old downloads
5. Large files
6. Duplicate files
7. Empty directories
8. Stale project directories
"""

import os
import subprocess
import time
from pathlib import Path

import pytest

from sysadmin.core.config import FileOrganiserConfig
from sysadmin.files.agent import FileOrganiserAgent


@pytest.fixture
def agent():
    return FileOrganiserAgent()


@pytest.fixture
def scan_config(tmp_path):
    return FileOrganiserConfig(
        scan_root=str(tmp_path),
        stale_days=30,
        downloads_stale_days=7,
        large_file_mb=1,  # 1MB threshold for easier testing
        similarity_threshold=0.75,
        skip_dirs=[".git", "node_modules", "__pycache__"],
    )


def _set_mtime_days_ago(path: Path, days: int):
    """Set file/dir modification time to N days ago."""
    old = time.time() - (days * 86400)
    os.utime(path, (old, old))


# ---------------------------------------------------------------------------
# Empty directories
# ---------------------------------------------------------------------------


class TestEmptyDirs:
    def test_detects_empty_dir(self, agent, scan_config, tmp_path):
        (tmp_path / "empty_folder").mkdir()
        findings = agent._scan(scan_config)
        assert len(findings["empty_dirs"]) >= 1
        assert any("empty_folder" in d for d in findings["empty_dirs"])

    def test_non_empty_dir_not_flagged(self, agent, scan_config, tmp_path):
        d = tmp_path / "has_content"
        d.mkdir()
        (d / "file.txt").write_text("content")
        findings = agent._scan(scan_config)
        # may-not-turn: a directory holding a file is not an empty dir and nothing else in
        # tmp_path is one, so empty_dirs is empty; the sibling above proves the scan fills it
        assert not any("has_content" in d for d in findings["empty_dirs"])


# ---------------------------------------------------------------------------
# Large files
# ---------------------------------------------------------------------------


class TestLargeFiles:
    def test_detects_large_file(self, agent, scan_config, tmp_path):
        big = tmp_path / "huge.bin"
        big.write_bytes(b"\x00" * (2 * 1024 * 1024))  # 2MB > 1MB threshold
        findings = agent._scan(scan_config)
        assert len(findings["large_files"]) >= 1
        assert any("huge.bin" in f["path"] for f in findings["large_files"])

    def test_small_file_not_flagged(self, agent, scan_config, tmp_path):
        small = tmp_path / "tiny.txt"
        small.write_text("hello")
        findings = agent._scan(scan_config)
        # may-not-turn: tiny.txt is under the size floor and nothing else in tmp_path clears it,
        # so large_files is empty; the huge.bin sibling above proves the scan fills it
        assert not any("tiny.txt" in f["path"] for f in findings["large_files"])


# ---------------------------------------------------------------------------
# Stale files
# ---------------------------------------------------------------------------


class TestStaleFiles:
    def test_detects_stale_file(self, agent, scan_config, tmp_path):
        stale = tmp_path / "old_report.txt"
        stale.write_text("ancient")
        _set_mtime_days_ago(stale, 60)  # 60 > 30 day threshold
        findings = agent._scan(scan_config)
        assert len(findings["stale_files"]) >= 1

    def test_recent_file_not_flagged(self, agent, scan_config, tmp_path):
        recent = tmp_path / "fresh.txt"
        recent.write_text("new")
        findings = agent._scan(scan_config)
        # may-not-turn: the same empty stale_files the assert below is about — this projection
        # is where it is first read, so it is declared here too rather than only there
        stale_paths = [f["path"] for f in findings["stale_files"]]
        # may-not-turn: a file written this second is not stale and nothing else in tmp_path is,
        # so stale_files is empty; the sibling above proves the scan fills it
        assert not any("fresh.txt" in p for p in stale_paths)


# ---------------------------------------------------------------------------
# Old downloads
# ---------------------------------------------------------------------------


class TestOldDownloads:
    def test_detects_old_download(self, agent, scan_config, tmp_path):
        downloads = tmp_path / "Downloads"
        downloads.mkdir()
        old_file = downloads / "installer.exe"
        old_file.write_text("data")
        _set_mtime_days_ago(old_file, 14)  # 14 > 7 day threshold

        findings = agent._scan(scan_config)
        assert len(findings["old_downloads"]) >= 1

    def test_recent_download_not_flagged(self, agent, scan_config, tmp_path):
        downloads = tmp_path / "Downloads"
        downloads.mkdir()
        new_file = downloads / "fresh.zip"
        new_file.write_text("data")

        findings = agent._scan(scan_config)
        # may-not-turn: the same empty old_downloads the assert below is about — this projection
        # is where it is first read, so it is declared here too rather than only there
        paths = [f["path"] for f in findings["old_downloads"]]
        # may-not-turn: a file written this second is not an old download and nothing else in
        # tmp_path is one, so old_downloads is empty; the sibling above proves the scan fills it
        assert not any("fresh.zip" in p for p in paths)


# ---------------------------------------------------------------------------
# Misplaced files
# ---------------------------------------------------------------------------


class TestMisplacedFiles:
    def test_image_outside_pictures(self, agent, scan_config, tmp_path):
        # Image in root, not in Pictures/
        img = tmp_path / "photo.jpg"
        img.write_bytes(b"\xff\xd8")  # JPEG magic bytes
        findings = agent._scan(scan_config)
        misplaced_images = findings.get("misplaced_files", {}).get("images", [])
        assert any("photo.jpg" in p for p in misplaced_images)

    def test_image_in_pictures_not_flagged(self, agent, scan_config, tmp_path):
        pics = tmp_path / "Pictures"
        pics.mkdir()
        img = pics / "photo.jpg"
        img.write_bytes(b"\xff\xd8")
        findings = agent._scan(scan_config)
        misplaced_images = findings.get("misplaced_files", {}).get("images", [])
        # may-not-turn: an image already in Pictures is where it belongs, so the images list is
        # empty; test_image_outside_pictures above proves the scan populates misplaced_files at
        # all
        assert not any("photo.jpg" in p for p in misplaced_images)

    def test_document_outside_documents(self, agent, scan_config, tmp_path):
        doc = tmp_path / "report.pdf"
        doc.write_bytes(b"%PDF")
        findings = agent._scan(scan_config)
        misplaced_docs = findings.get("misplaced_files", {}).get("documents", [])
        assert any("report.pdf" in p for p in misplaced_docs)


# ---------------------------------------------------------------------------
# Duplicate files
# ---------------------------------------------------------------------------


class TestDuplicates:
    def test_detects_duplicates(self, agent, scan_config, tmp_path):
        content = b"x" * 2048  # >1KB to trigger duplicate check
        d1 = tmp_path / "dir1"
        d2 = tmp_path / "dir2"
        d1.mkdir()
        d2.mkdir()
        (d1 / "file.dat").write_bytes(content)
        (d2 / "copy.dat").write_bytes(content)

        findings = agent._scan(scan_config)
        assert len(findings["duplicates"]) >= 1
        dup_group = findings["duplicates"][0]
        assert dup_group["count"] == 2

    def test_different_files_not_duplicates(self, agent, scan_config, tmp_path):
        d1 = tmp_path / "a"
        d2 = tmp_path / "b"
        d1.mkdir()
        d2.mkdir()
        (d1 / "file1.dat").write_bytes(b"x" * 2048)
        (d2 / "file2.dat").write_bytes(b"y" * 2048)

        findings = agent._scan(scan_config)
        assert len(findings["duplicates"]) == 0


class TestOnlyTrueCopiesAreDuplicates:
    """SNAG-FILES-003: the fingerprint is a pre-filter, never the report."""

    MB = 1024 * 1024

    def test_a_hardlink_pair_is_one_copy(self, agent, scan_config, tmp_path):
        original = tmp_path / "a" / "same.bin"
        original.parent.mkdir()
        original.write_bytes(b"once" * 1024)
        (tmp_path / "b").mkdir()
        os.link(original, tmp_path / "b" / "same.bin")

        assert agent._scan(scan_config)["duplicates"] == []

    def test_a_shared_first_megabyte_is_not_a_copy(
        self, agent, scan_config, tmp_path
    ):
        head = b"h" * self.MB
        (tmp_path / "a").mkdir()
        (tmp_path / "b").mkdir()
        (tmp_path / "a" / "one.bin").write_bytes(head + b"1" * 4096)
        (tmp_path / "b" / "two.bin").write_bytes(head + b"2" * 4096)

        assert agent._scan(scan_config)["duplicates"] == []

    def test_a_symlink_is_not_a_copy(self, agent, scan_config, tmp_path):
        target = tmp_path / "a" / "real.bin"
        target.parent.mkdir()
        target.write_bytes(b"real" * 1024)
        (tmp_path / "b").mkdir()
        (tmp_path / "b" / "link.bin").symlink_to(target)

        assert agent._scan(scan_config)["duplicates"] == []

    def test_a_link_beside_a_copy_is_listed_and_not_priced(
        self, agent, scan_config, tmp_path
    ):
        content = b"c" * (2 * self.MB)
        for d in ("a", "b"):
            (tmp_path / d).mkdir()
            (tmp_path / d / "same.bin").write_bytes(content)
        os.link(tmp_path / "a" / "same.bin", tmp_path / "a" / "link.bin")

        (group,) = agent._scan(scan_config)["duplicates"]

        assert len(group["files"]) == 3
        assert group["count"] == 2
        assert group["reclaimable_mb"] == 2.0

    def test_one_fingerprint_splits_into_its_true_groups(
        self, agent, scan_config, tmp_path
    ):
        head = b"h" * self.MB
        for d in ("a", "b", "c", "d"):
            (tmp_path / d).mkdir()
        for d, tail in (("a", b"1"), ("b", b"1"), ("c", b"2"), ("d", b"2")):
            (tmp_path / d / "f.bin").write_bytes(head + tail * 4096)

        groups = agent._scan(scan_config)["duplicates"]

        assert sorted(g["count"] for g in groups) == [2, 2]
        assert len({g["hash"] for g in groups}) == 2


class TestTheOtherStoredCountsAreUntruncated:
    """SNAG-FILES-005: three more counts were taken from lists already cut.

    Every audit row stored 200 empty directories, 100 similar-folder
    groups and 500 stale files, each the length of its cut list.  Driven
    through ``_execute``, because the counts are taken there.
    """

    EMPTY = 201
    SIMILAR = 101
    STALE = 501

    @pytest.fixture
    def stored(self, agent, scan_config, tmp_path):
        import asyncio
        from types import SimpleNamespace
        from unittest.mock import patch

        # 101 names, each in two parents: 202 folders in 101 groups, all
        # but one empty.  At a threshold of 1.0 the fuzzy pass adds none,
        # and no category claims ``.old``, so no file is misplaced too.
        scan_config.similarity_threshold = 1.0
        for i in range(self.SIMILAR):
            (tmp_path / "a" / f"n{i}").mkdir(parents=True)
            (tmp_path / "b" / f"n{i}").mkdir(parents=True)
        for i in range(self.STALE):
            old = tmp_path / "a" / "n0" / f"f{i}.old"
            old.write_text("x")
            _set_mtime_days_ago(old, 60)

        added: list = []
        session = SimpleNamespace(add=added.append)
        config = SimpleNamespace(
            agents=SimpleNamespace(file_organiser=scan_config),
            projects_root=str(tmp_path / "projects"),
        )
        with patch("sysadmin.files.agent.get_config", return_value=config):
            result = asyncio.run(agent._execute(session))
        (audit,) = added
        return audit, result

    def test_the_row_counts_everything_found(self, stored):
        audit, _ = stored
        assert audit.empty_dirs_count == self.EMPTY
        assert audit.similar_folders_count == self.SIMILAR
        assert audit.stale_files_count == self.STALE

    def test_the_findings_blob_repeats_the_full_counts(self, stored):
        audit, _ = stored
        assert audit.findings["quick_wins"]["empty_dirs"] == self.EMPTY
        assert audit.findings["stale_files_count"] == self.STALE

    def test_the_stored_lists_are_still_cut(self, stored):
        audit, _ = stored
        assert len(audit.findings["empty_dirs"]) == 100
        assert len(audit.findings["similar_folders"]) == 50

    def test_the_scan_s_own_lists_are_still_cut(self, agent, scan_config, stored):
        findings = agent._scan(scan_config)
        assert len(findings["empty_dirs"]) == 200
        assert len(findings["similar_folders"]) == 100
        assert len(findings["stale_files"]) == 500

    def test_the_run_sums_the_full_counts(self, stored):
        _, result = stored
        assert result.findings_count == self.EMPTY + self.SIMILAR


class TestWhatTheCleanReaches:
    """SNAG-FILES-011: the scan counts apart what the duplicate clean reaches.

    On 2026-12-15 the action list titled the item by the scan's 24,354
    groups, while the clean, which never enters the projects root, Wine
    prefixes, game folders or the protected names, reached 7,941 groups
    holding 350.0 MB.  The scan's own list and count stay whole: the
    status, trends and review read them.
    """

    @pytest.fixture
    def tree(self, tmp_path):
        projects = tmp_path / "projects"

        def group(i: int, *folders: Path, kb: int = 2) -> None:
            content = i.to_bytes(4, "big") * (256 * kb)
            for folder in folders:
                folder.mkdir(parents=True, exist_ok=True)
                (folder / f"g{i}.bin").write_bytes(content)

        # Reached: three copies of 2 KB, and two of 200 KB.
        group(1, tmp_path / "a", tmp_path / "b", tmp_path / "c")
        group(2, tmp_path / "d", tmp_path / "e", kb=200)
        # Never reached: under the projects root, a Wine prefix, a
        # protected name and the Flutter toolchain, and a pair split
        # across the projects root.
        group(3, projects / "x", projects / "y")
        group(4, tmp_path / "w" / "drive_c", tmp_path / "f")
        group(5, tmp_path / "v" / "site-packages", tmp_path / "g")
        group(6, projects / "z", tmp_path / "h")
        # The Flutter toolchain (SNAG-FILES-010).
        group(7, tmp_path / "fvm" / "versions" / "3.24.0", tmp_path / "fvm" / "cache.git")
        return tmp_path, projects

    def test_the_reachable_figures_leave_out_what_the_clean_never_enters(
        self, agent, scan_config, tree
    ):
        _, projects = tree
        findings = agent._scan(scan_config, [projects.resolve()])

        # 2 × 2 KB + 1 × 200 KB redundant: 204 KB, 0.2 MB.
        assert findings["duplicates_reachable"] == {
            "groups": 2,
            "copies": 3,
            "mb": 0.2,
        }

    def test_the_scan_still_counts_every_group(self, agent, scan_config, tree):
        _, projects = tree
        findings = agent._scan(scan_config, [projects.resolve()])

        assert findings["duplicate_groups_total"] == 7
        assert len(findings["duplicates"]) == 7

    def test_the_reachable_figures_match_the_clean_s_plan(
        self, agent, scan_config, tree
    ):
        from sysadmin.files.actions import plan_duplicate_cleanup

        _, projects = tree
        excluded = [projects.resolve()]
        reachable = agent._scan(scan_config, excluded)["duplicates_reachable"]
        plan = plan_duplicate_cleanup(scan_config, excluded)

        assert reachable["copies"] == len(plan.operations)
        assert reachable["groups"] == len({op.keep_path for op in plan.operations})

    def test_the_stored_findings_keep_the_reachable_figures(
        self, agent, scan_config, tree
    ):
        _, projects = tree
        findings = agent._scan(scan_config, [projects.resolve()])

        stored = agent._serialise_findings(findings)

        assert stored["duplicates_reachable"]["groups"] == 2


class TestTheStoredGroupCountIsUntruncated:
    """SNAG-FILES-004: the scan lists 200 groups and the row counts them all.

    ``_scan`` cuts its duplicate list to 200, and ``_execute`` counted
    that list, so every audit row stored 200 against 24,378 true groups
    on 2026-12-13.  Driven through ``_execute``, because the count is
    taken there.
    """

    GROUPS = 201

    @pytest.fixture
    def stored(self, agent, scan_config, tmp_path):
        import asyncio
        from types import SimpleNamespace
        from unittest.mock import patch

        for d in ("a", "b"):
            (tmp_path / d).mkdir()
        for i in range(self.GROUPS):
            content = i.to_bytes(4, "big") * 512  # 2 KB, distinct per group
            (tmp_path / "a" / f"f{i}.bin").write_bytes(content)
            (tmp_path / "b" / f"f{i}.bin").write_bytes(content)

        added: list = []
        session = SimpleNamespace(add=added.append)
        config = SimpleNamespace(
            agents=SimpleNamespace(file_organiser=scan_config),
            projects_root=None,
        )
        with patch("sysadmin.files.agent.get_config", return_value=config):
            result = asyncio.run(agent._execute(session))
        (audit,) = added
        return audit, result

    def test_the_row_counts_every_group(self, stored):
        audit, _ = stored
        assert audit.duplicate_groups_count == self.GROUPS

    def test_the_stored_list_is_still_cut(self, stored):
        audit, _ = stored
        assert len(audit.findings["duplicates"]) == 50

    def test_the_run_sums_the_full_count(self, stored):
        audit, result = stored
        assert result.findings_count >= self.GROUPS
        assert result.details["total_issues"] == result.findings_count

    def test_the_scan_lists_200_and_totals_the_rest(
        self, agent, scan_config, stored
    ):
        findings = agent._scan(scan_config)
        assert len(findings["duplicates"]) == 200
        assert findings["duplicate_groups_total"] == self.GROUPS


# ---------------------------------------------------------------------------
# Stale project directories
# ---------------------------------------------------------------------------


class TestStaleProjectDirs:
    def test_detects_pycache(self, agent, tmp_path):
        # Use config that doesn't skip __pycache__
        config = FileOrganiserConfig(
            scan_root=str(tmp_path),
            stale_days=180,
            downloads_stale_days=30,
            large_file_mb=100,
            similarity_threshold=0.75,
            skip_dirs=[".git"],  # Don't skip __pycache__ so it gets scanned
        )
        cache = tmp_path / "project" / "__pycache__"
        cache.mkdir(parents=True)
        (cache / "module.pyc").write_bytes(b"\x00" * 100)

        findings = agent._scan(config)
        assert len(findings["stale_project_dirs"]) >= 1
        assert any(d["type"] == "__pycache__" for d in findings["stale_project_dirs"])

    def test_detects_venv(self, agent, tmp_path):
        """Detect .venv-style dirs that don't start with '.' (venv)."""
        config = FileOrganiserConfig(
            scan_root=str(tmp_path),
            stale_days=180,
            downloads_stale_days=30,
            large_file_mb=100,
            similarity_threshold=0.75,
            skip_dirs=[".git"],
        )
        venv = tmp_path / "project" / "venv"
        venv.mkdir(parents=True)
        (venv / "pyvenv.cfg").write_text("home = /usr/bin")

        findings = agent._scan(config)
        assert any(d["type"] == "venv" for d in findings["stale_project_dirs"])

    def test_dot_prefixed_stale_dirs_skipped(self, agent, tmp_path):
        """Dirs starting with '.' (e.g. .pytest_cache) are filtered by os.walk."""
        config = FileOrganiserConfig(
            scan_root=str(tmp_path),
            stale_days=180,
            downloads_stale_days=30,
            large_file_mb=100,
            similarity_threshold=0.75,
            skip_dirs=[".git"],
        )
        cache = tmp_path / "project" / ".pytest_cache"
        cache.mkdir(parents=True)
        (cache / "data.json").write_text("{}")

        findings = agent._scan(config)
        # .pytest_cache starts with '.' so it's filtered out by the hidden-dir check
        # may-not-turn: a dot-prefixed directory is filtered by os.walk before the scan can list
        # it, which is exactly what this asserts, so stale_project_dirs is empty by construction
        # rather than by accident
        assert not any(d["type"] == ".pytest_cache" for d in findings["stale_project_dirs"])

    def test_a_folder_inside_a_listed_folder_is_not_listed_again(self, agent, tmp_path):
        """SNAG-FILES-006: only the outer folder is listed and priced.

        A Rust ``target`` holds ``debug/build``, both stale names, so the
        walk listed both and the build's bytes were priced twice: 24 of
        the 50 stored paths on 2026-12-15 sat inside another, 2,560 MB.
        ``p/build-x/dist`` shares a string prefix with ``p/build`` without
        lying inside it, so a ``startswith`` test would drop it wrongly.
        """
        config = FileOrganiserConfig(
            scan_root=str(tmp_path),
            stale_days=180,
            downloads_stale_days=30,
            large_file_mb=100,
            similarity_threshold=0.75,
            skip_dirs=[".git"],
        )
        mib = 1024 * 1024
        target = tmp_path / "rust" / "target"
        (target / "debug" / "build").mkdir(parents=True)
        (target / "debug" / "app").write_bytes(b"\x00" * mib)
        (target / "debug" / "build" / "out.o").write_bytes(b"\x00" * mib)
        build = tmp_path / "p" / "build"
        build.mkdir(parents=True)
        (build / "a.o").write_bytes(b"\x00" * mib)
        dist = tmp_path / "p" / "build-x" / "dist"
        dist.mkdir(parents=True)
        (dist / "a.whl").write_bytes(b"\x00" * mib)

        findings = agent._scan(config)

        listed = {d["path"]: d["size_mb"] for d in findings["stale_project_dirs"]}
        assert listed == {str(target): 2.0, str(build): 1.0, str(dist): 1.0}
        assert findings["stale_project_dirs_total_bytes"] == 4 * mib

    def test_folders_git_tracks_and_the_flutter_sdk_are_not_listed(
        self, agent, tmp_path, scan_config, monkeypatch
    ):
        """The advice is to delete these, and it picks them by name alone.

        On 2026-12-31 twelve of the 36 listed held files git tracks, ten of
        them Flutter SDK source under ``~/fvm``.  A folder git ignores is
        still listed, as is one in no repository.  ``GIT_DIR`` is set
        because a git hook sets it, and it would point the check at the
        wrong repository.
        """
        repo = tmp_path / "repo"
        for folder in ("target", "build", "web/dist"):
            (repo / folder).mkdir(parents=True)
            (repo / folder / "f").write_text("x")
        (repo / ".gitignore").write_text("build/\n")
        clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        for args in (["init", "-q"], ["add", "."]):
            subprocess.run(["git", *args], cwd=repo, env=clean, check=True, timeout=30)
        sdk = tmp_path / "fvm" / "versions" / "3" / "build"
        sdk.mkdir(parents=True)
        (sdk / "f").write_text("x")
        loose = tmp_path / "loose" / "build"
        loose.mkdir(parents=True)
        (loose / "f").write_text("x")
        monkeypatch.setenv("GIT_DIR", str(tmp_path / "elsewhere"))

        findings = agent._scan(scan_config)

        assert {d["path"] for d in findings["stale_project_dirs"]} == {
            str(repo / "build"),
            str(loose),
        }

    @pytest.mark.parametrize(
        "fault",
        [
            FileNotFoundError("git"),
            subprocess.TimeoutExpired("git", 1),
            subprocess.CalledProcessError(128, "git"),
        ],
    )
    def test_a_folder_git_cannot_answer_for_is_not_listed(
        self, agent, tmp_path, scan_config, monkeypatch, fault
    ):
        """Not knowing must not read as safe to delete, nor stop the scan."""
        build = tmp_path / "repo" / "build"
        build.mkdir(parents=True)
        (build / "f").write_text("x")
        (tmp_path / "repo" / ".git").mkdir()

        def fail(*args, **kwargs):
            raise fault

        monkeypatch.setattr("sysadmin.files.agent.subprocess.run", fail)

        assert agent._scan(scan_config)["stale_project_dirs"] == []


# ---------------------------------------------------------------------------
# Similar folders
# ---------------------------------------------------------------------------


class TestSimilarFolders:
    def test_exact_normalised_match(self, agent, tmp_path):
        (tmp_path / "my_project").mkdir()
        (tmp_path / "subdir").mkdir()
        (tmp_path / "subdir" / "my-project").mkdir()

        dirs = [tmp_path / "my_project", tmp_path / "subdir" / "my-project"]
        result = agent._find_similar_folders(dirs, tmp_path, 0.75)
        assert len(result) >= 1

    def test_no_similarity_for_distinct_names(self, agent, tmp_path):
        dirs = [tmp_path / "alpha", tmp_path / "beta"]
        for d in dirs:
            d.mkdir()
        result = agent._find_similar_folders(dirs, tmp_path, 0.75)
        assert len(result) == 0


# ---------------------------------------------------------------------------
# Serialisation and quick wins
# ---------------------------------------------------------------------------


class TestSerialisation:
    def test_serialise_truncates(self, agent):
        findings = {
            "similar_folders": [["a", "b"]] * 100,
            "misplaced_files": {"images": ["img"] * 100},
            "old_downloads": [{"path": "x"}] * 200,
            "large_files": [{"path": "x", "size_mb": 1}] * 100,
            "duplicates": [{"hash": "x", "files": [], "count": 0}] * 100,
            "empty_dirs": ["dir"] * 300,
            "stale_project_dirs": [{"path": "x", "size_mb": 1, "type": "__pycache__"}] * 100,
            "stale_files": [{"path": "x"}] * 1000,
        }
        serialised = agent._serialise_findings(findings)
        assert len(serialised["similar_folders"]) <= 50
        assert len(serialised["misplaced_files"]["images"]) <= 50
        assert len(serialised["empty_dirs"]) <= 100

    def test_quick_wins_counts_caches(self, agent):
        findings = {
            "empty_dirs": ["a", "b"],
            "stale_project_dirs": [
                {"type": "__pycache__", "size_mb": 5},
                {"type": ".pytest_cache", "size_mb": 2},
                {"type": "node_modules", "size_mb": 500},
            ],
        }
        qw = agent._identify_quick_wins(findings)
        assert qw["empty_dirs"] == 2
        assert qw["stale_caches"] == 2  # __pycache__ + .pytest_cache
        assert qw["stale_cache_mb"] == 7
