"""Offline tests for the smoke judge only. Fixtures cannot certify an Unreal run."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from smoke import movement_warnings, tick_report, Sample, Session, progressed, replicated


HOST = Sample.parse("1,1,1,-1,5,5,4,5,7,3,0,4.2,13")
FIRST = Sample.parse("0,0,1,0,5,5,4,5,7,0,0,3.9,12.8")


class SmokeJudge(unittest.TestCase):
    @patch("smoke.subprocess.CREATE_NO_WINDOW", 0x08000000, create=True)
    @patch("smoke.subprocess.Popen")
    def test_no_desktop_windows(self, launch):
        session = Session.__new__(Session)
        session.editor, session.directory = Path("editor"), Path("logs")
        session.packaged = False
        session.token, session.port, session.peers, session.report = "test", 7777, {}, {}
        for name in ("server", "first", "second"):
            session.start(name)
            args = launch.call_args.args[0]
            for flag in ("-RenderOffScreen", "-nullrhi", "-unattended", "-nosplash",
                         "-MULTIHOME=127.0.0.1"):
                self.assertIn(flag, args)
            self.assertEqual(launch.call_args.kwargs["creationflags"], 0x08000000)

    def test_package_layout(self):
        with tempfile.TemporaryDirectory() as folder:
            game = Path(folder) / "Fracture"
            binary = game / "Binaries/Win64/Fracture.exe"
            with self.assertRaises(ValueError):
                Session(binary, 1, True)
            (game / "Content/Paks").mkdir(parents=True)
            session = Session(binary, 1, True)
            self.assertEqual(session.directory.parent, game / "Saved/Smoke")

    def test_listen_host(self):
        local = HOST._replace(owned=0)
        self.assertTrue(replicated({"server": local}, 1, True))
        self.assertFalse(replicated({"server": HOST}, 1, True))
        second = FIRST._replace(owned=1, moon_bots=4)
        dual = {"server": local._replace(players=2, moon_bots=4), "second": second}
        self.assertTrue(replicated(dual, 2, True))
        self.assertFalse(replicated(dual, 2))

    def test_unresolved_floor(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "first.log").write_text("LogNetPlayerMovement: ignoring server correction!")
            (root / "server.log").write_text("FNetGUIDCache::SupportsObject: StaticMeshComponent")
            (root / "second.log").write_text("LogInit: loaded")
            self.assertEqual(movement_warnings(root), {"server": 1, "first": 1, "second": 0})

    def test_server_intervals(self):
        stamps = [i/60 for i in range(1801)]
        report = tick_report(stamps, 30)
        self.assertTrue(report["meets60Hz"])
        self.assertAlmostEqual(report["p99Ms"], 1000/60)
        stamps[-1] += .12
        report = tick_report(stamps, 30)
        self.assertFalse(report["meets60Hz"])
        self.assertEqual(report["over50Ms"], 1)
        self.assertAlmostEqual(report["worstMs"], 120+1000/60)
        for bad in ([], [0, 1], [0, 0, 31], [2, 1, 40], [0, float("nan"), 31]):
            with self.assertRaises(ValueError):
                tick_report(bad, 30)

    def test_authority_and_fill(self):
        self.assertTrue(replicated(dict(server=HOST, first=FIRST), 1))
        for wrong in (HOST._replace(authority=0), HOST._replace(players=2),
                      HOST._replace(moon_bots=4), HOST._replace(sun=6)):
            self.assertFalse(replicated(dict(server=wrong, first=FIRST), 1))
        self.assertFalse(replicated(dict(server=HOST, first=FIRST._replace(owned=1)), 1))
        self.assertFalse(replicated(dict(server=HOST, first=FIRST._replace(authority=1)), 1))

    def test_two_clients(self):
        server = HOST._replace(players=2, moon_bots=4)
        first = FIRST._replace(moon_bots=4)
        rows = dict(server=server, first=first, second=first._replace(owned=1))
        self.assertTrue(replicated(rows, 2))
        self.assertFalse(replicated(dict(rows, second=first), 2))
        self.assertFalse(replicated(dict(rows, first=first._replace(moon_score=0)), 2))
        del rows["second"]
        self.assertFalse(replicated(rows, 2))

    def test_progress_requires_hits_occupancy_and_client_score(self):
        start = dict(server=HOST._replace(moon_score=0), first=FIRST._replace(moon_score=0))
        end = dict(server=HOST, first=FIRST)
        self.assertTrue(progressed(start, end))
        self.assertFalse(progressed(start, dict(end, server=HOST._replace(active=0))))
        self.assertFalse(progressed(start, dict(end, server=HOST._replace(hits=0))))
        self.assertFalse(progressed(start, dict(end, first=start["first"])))

    def test_disconnect_reset(self):
        empty = Sample.parse("1,1,0,-1,0,0,0,0,0,0,0,0,24.5")
        self.assertTrue(replicated(dict(server=empty), 0))
        self.assertFalse(replicated(dict(server=empty._replace(sun_bots=1)), 0))
        self.assertFalse(replicated(dict(server=empty._replace(sun_score=.1)), 0))

    def test_reject_corrupt_samples(self):
        for value in ("nan", "-1", "101"):
            with self.assertRaises(ValueError):
                Sample.parse(f"1,1,1,-1,5,5,4,5,7,3,0,{value},13")

    def test_read_only_complete_rows_and_fail_on_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            session = Session.__new__(Session)
            session.directory = Path(folder)
            peer = Mock(pid=42, returncode=1)
            peer.poll.return_value = None
            session.peers = {"server": peer}
            self.assertEqual(session.collect(), {})
            session.path(peer, "csv").write_text("1,1,1,-1,5,5,4,5,7,3,0,4.2,13\n1,1,")
            self.assertEqual(session.collect(), {"server": HOST})
            peer.poll.return_value = 1
            with self.assertRaises(RuntimeError):
                session.collect()


if __name__ == "__main__":
    unittest.main()
