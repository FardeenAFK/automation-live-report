"""End-to-end checks. Run:  python3 -m unittest discover tests"""
import json, os, subprocess, sys, tempfile, threading, unittest, urllib.error, urllib.request
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
EXPECT = ['report.html']


class ToolTest(unittest.TestCase):
    def run_tool(self, out):
        return subprocess.run([sys.executable, os.path.join(ROOT, "run.py")], capture_output=True, text=True, env=dict(os.environ, AFK_OUT=out))

    def test_makes_every_output(self):
        with tempfile.TemporaryDirectory() as out:
            r = self.run_tool(out)
            self.assertEqual(r.returncode, 0, r.stderr)
            for f in EXPECT:
                p = os.path.join(out, f)
                self.assertTrue(os.path.isfile(p), f + " was not made")
                self.assertGreater(os.path.getsize(p), 20, f + " is empty")

    def test_second_run_is_safe(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(self.run_tool(out).returncode, 0)
            self.assertEqual(self.run_tool(out).returncode, 0)

    def test_nothing_is_sent_without_a_mail_account(self):
        with tempfile.TemporaryDirectory() as out:
            self.run_tool(out)
            env = {k: v for k, v in os.environ.items() if not k.startswith("SMTP_")}
            r = subprocess.run([sys.executable, os.path.join(ROOT, "send.py")], capture_output=True, text=True, env=dict(env, AFK_OUT=out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("emails sent", r.stdout)

    def test_screen_runs_the_tool(self):
        import ui
        ui.reset()
        srv = ThreadingHTTPServer(("127.0.0.1", 0), ui.make_handler({"title": "t", "tagline": "g", "steps": []}))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % srv.server_address[1]
        try:
            self.assertIn(b"Run the automation", urllib.request.urlopen(base + "/").read())
            self.assertTrue(json.load(urllib.request.urlopen(base + "/api/state"))["inputs"])
            res = json.load(urllib.request.urlopen(urllib.request.Request(base + "/api/run", data=b"{}", method="POST")))
            self.assertTrue(res["ok"], res["log"])
            made = [x["path"] for x in res["files"]]
            for f in EXPECT:
                self.assertIn(f, made)
            with self.assertRaises(urllib.error.HTTPError):                 # the screen only serves its own results
                urllib.request.urlopen(base + "/out/%2e%2e/%2e%2e/run.py")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
