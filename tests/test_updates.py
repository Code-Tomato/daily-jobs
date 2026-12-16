"""Offline release transitions, cache recovery and independent personal boards."""
import contextlib
import gzip
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/find-jobs/scripts"))
import changes
import jobs


def snapshot(path, entries):
    offset = 0
    with gzip.open(path, "wb") as f:
        for jid, title, length in entries:
            r = {"id": jid, "company": "Test", "title": title, "family": "software", "level": "intern",
                 "location": "Austin, TX", "url": "https://example.org/job", "seen": "2026-01-01", "x": [offset, length]}
            f.write(changes.compact(r) + b"\n")
            offset += length


class Updates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.root / "cache"
        self.cache.mkdir()
        self.ws = self.root / "personal"
        self.old = self.cache / "jobs.jsonl.gz"
        self.new = self.root / "jobs.jsonl.gz"
        self.patchfile = self.root / "changes.jsonl.gz"
        self.resume = self.root / "resume.md"
        self.resume.write_text("PrivateExampleEmail\n" + "Python and Rust, SQL databases, Linux, software design. " * 6)
        snapshot(self.old, [("a", "Python", 4), ("b", "Old", 3), ("c", "Gone", 1), ("d", "Marketing", 4)])
        snapshot(self.new, [("d", "Marketing", 2), ("a", "Python", 5), ("b", "Updated", 6), ("e", "Rust", 1)])
        (self.cache / "meta.json").write_text('{"tag":"old"}')
        (self.cache / "excerpts.dict").write_bytes(b"before")
        info = changes.build(self.old, self.new, self.patchfile, "old", "new")
        self.meta = {"tag": "new", "date": "2026-01-02", "postings": 4, "companies": 1, "changes": info}
        self.calls = []
        for name, val in (("CACHE", str(self.cache)), ("_get", self.get), ("ACTIVE_WS", None)):
            mock = patch.object(jobs, name, val)
            mock.start()
            self.addCleanup(mock.stop)

    def get(self, url, **kwargs):
        name = url.split("/")[-1]
        self.calls.append(name)
        if name == "meta.json":
            data = json.dumps(self.meta).encode()
        elif name == "excerpts.dict":
            data = b"after"
        else:
            data = (self.root / name).read_bytes()
        f = io.BytesIO(data)
        f.headers = {}
        return f

    def run_cli(self, *args, code=0):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            result = jobs.main(["--workspace", str(self.ws), *args])
        self.assertEqual(result, code, out.getvalue())
        return out.getvalue()

    def test_exact_rebuild_after_reorder_resize_and_edits(self):
        self.assertEqual(self.meta["changes"]["counts"], {"added": 1, "changed": 1, "removed": 1})
        self.assertIn("Applied changes", self.run_cli("update"))
        self.assertNotIn("jobs.jsonl.gz", self.calls)
        self.assertEqual((self.cache / "jobs.jsonl").read_bytes(), gzip.decompress(self.new.read_bytes()))
        self.calls.clear()
        self.run_cli("update")
        self.assertEqual(self.calls, ["meta.json"])

    def test_wrong_base_and_force_download_snapshot(self):
        self.meta["changes"]["base"] = "missed"
        self.run_cli("update")
        self.run_cli("update", "--force")
        self.assertNotIn("changes.jsonl.gz", self.calls)
        self.assertEqual(self.calls.count("jobs.jsonl.gz"), 2)

    def test_corrupt_patch_falls_back(self):
        self.patchfile.write_bytes(self.patchfile.read_bytes()[:-8])
        self.run_cli("update")
        self.assertIn("jobs.jsonl.gz", self.calls)
        self.assertEqual(self.old.read_bytes(), self.new.read_bytes())

    def test_wrong_digest_keeps_old_cache(self):
        old = self.old.read_bytes()
        self.meta["changes"]["sha256"] = "bad"
        self.run_cli("update", code=1)
        self.assertEqual(self.old.read_bytes(), old)
        self.assertEqual(jobs.meta()["tag"], "old")
        self.assertEqual((self.cache / "excerpts.dict").read_bytes(), b"before")

    def test_personal_board(self):
        with patch.object(jobs, "excerpts", return_value={"a": "Linux SQL databases"}) as lookup:
            self.run_cli("setup", "--resume", str(self.resume), "--family", "software", "--level", "intern", "--limit", "1")
            self.assertEqual(len(lookup.call_args.args[0]), 2)
            page = (self.ws / "board.html").read_text()
            self.assertIn("Python", page)
            self.assertIn("linux", page)
            self.assertNotIn("PrivateExampleEmail", page)
            self.assertFalse((self.ws / "verdicts.jsonl").exists())
            self.run_cli("track", "a", "applied")
            self.run_cli("refresh")
            page = (self.ws / "board.html").read_text()
            self.assertIn('data-status="applied"', page)
            self.assertIn("Rust", page)
            self.assertEqual(jobs.statuses(self.ws)["a"]["status"], "applied")
            self.ws = self.root / "other"
            self.run_cli("refresh", code=1)
            self.assertFalse(jobs.statuses(self.ws))

    def test_bad_profile_before_download(self):
        self.run_cli("setup", "--resume", str(self.resume), "--level", "something", code=1)
        self.run_cli("setup", "--resume", str(self.resume), "--state", code=1)
        self.run_cli("setup", "--resume", str(self.resume), "--limit", "0", code=1)
        self.assertEqual(self.calls, [])

    def test_publisher_uses_previous_public_tag_and_final_rerun_tag(self):
        import importlib
        import shutil
        from types import SimpleNamespace
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
        publish = importlib.import_module("publish")
        uploads = []

        def gh(*args, **kwargs):
            if args[:2] == ("release", "view"):
                if args[2] == "--json":
                    return SimpleNamespace(returncode=0, stdout='{"tagName":"new"}')
                return SimpleNamespace(returncode=int(args[2] != "new"), stdout='{"isDraft":false}')
            if args[1] == "download":
                self.assertEqual(args[2], "new")
                shutil.copy(self.old, Path(args[-1]) / "jobs.jsonl.gz")
            if args[1] == "upload":
                uploads.append(Path(args[3]).name)
            return SimpleNamespace(returncode=0, stdout="[]")

        (self.root / "meta.json").write_text(json.dumps(dict(self.meta, new_today=1)))
        with patch.object(publish, "gh", side_effect=gh):
            publish.release(str(self.root))
        self.assertIn("changes.jsonl.gz", uploads)
        self.assertEqual(json.loads((self.root / "meta.json").read_text())["changes"]["base"], "new")
        with gzip.open(self.patchfile) as f:
            self.assertEqual(json.loads(f.readline())["target"], "new-2")
