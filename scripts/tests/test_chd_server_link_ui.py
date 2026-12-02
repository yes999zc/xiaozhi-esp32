import os
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEADER = ROOT / "main/boards/chd/chd-esp32s3-box/server_link_ui.h"
CXX_CMD = shlex.split(os.environ.get("CXX", "c++"))

HARNESS = r"""
#include <cassert>
#include <cstring>
#include <iostream>
#include "server_link_ui.h"

int main() {
    using namespace chd;

    // Active WS link always reports Online ("在线") with breathing green dot.
    assert(ResolveServerLinkVisual(true, true, true) == ServerLinkVisual::kOnline);
    assert(ResolveServerLinkVisual(true, true, false) == ServerLinkVisual::kOnline);
    assert(ResolveServerLinkVisual(false, true, false) == ServerLinkVisual::kOnline);
    assert(std::strcmp(ServerLinkText(ServerLinkVisual::kOnline), "在线") == 0);
    assert(ServerLinkDotColor(ServerLinkVisual::kOnline) == 0x30D158);
    assert(ServerLinkTextColor(ServerLinkVisual::kOnline) == 0x202B2D);
    assert(ServerLinkDotBreathing(ServerLinkVisual::kOnline) == true);
    assert(ServerLinkAvatarOpacity(ServerLinkVisual::kOnline, false) == 255);
    assert(ServerLinkAvatarOpacity(ServerLinkVisual::kOnline, true) == 77);

    // Wi-Fi up + HTTP control server synced + WS closed reports Standby ("待机") with steady green dot.
    assert(ResolveServerLinkVisual(true, false, true) == ServerLinkVisual::kStandby);
    assert(std::strcmp(ServerLinkText(ServerLinkVisual::kStandby), "待机") == 0);
    assert(ServerLinkDotColor(ServerLinkVisual::kStandby) == 0x30D158);
    assert(ServerLinkTextColor(ServerLinkVisual::kStandby) == 0x202B2D);
    assert(ServerLinkDotBreathing(ServerLinkVisual::kStandby) == false);
    assert(ServerLinkAvatarOpacity(ServerLinkVisual::kStandby, false) == 204);
    assert(ServerLinkAvatarOpacity(ServerLinkVisual::kStandby, true) == 77);

    // Wi-Fi down OR HTTP control server unreachable/failed with WS closed reports Offline ("离线").
    assert(ResolveServerLinkVisual(false, false, true) == ServerLinkVisual::kOffline);
    assert(ResolveServerLinkVisual(false, false, false) == ServerLinkVisual::kOffline);
    assert(ResolveServerLinkVisual(true, false, false) == ServerLinkVisual::kOffline);
    assert(std::strcmp(ServerLinkText(ServerLinkVisual::kOffline), "离线") == 0);
    assert(ServerLinkDotColor(ServerLinkVisual::kOffline) == 0x8A8F8D);
    assert(ServerLinkTextColor(ServerLinkVisual::kOffline) == 0x8A8F8D);
    assert(ServerLinkDotBreathing(ServerLinkVisual::kOffline) == false);
    assert(ServerLinkAvatarOpacity(ServerLinkVisual::kOffline, false) == 102);
    assert(ServerLinkAvatarOpacity(ServerLinkVisual::kOffline, true) == 77);

    std::cout << "ALL_SERVER_LINK_UI_TESTS_PASSED\n";
    return 0;
}
"""


class TestChdServerLinkUi(unittest.TestCase):
    @unittest.skipUnless(CXX_CMD and shutil.which(CXX_CMD[0]), "requires a host C++ compiler")
    def test_server_link_visual_states(self):
        self.assertTrue(HEADER.is_file(), f"missing {HEADER}")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "test_server_link_ui.cc"
            exe = Path(tmp) / "test_server_link_ui"
            src.write_text(HARNESS, encoding="utf-8")
            compile_cmd = CXX_CMD + [
                "-std=c++17", "-Wall", "-Wextra", "-Werror",
                f"-I{HEADER.parent}", str(src), "-o", str(exe),
            ]
            res = subprocess.run(compile_cmd, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, msg=f"compile failed:\n{res.stderr}")
            run = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, msg=f"run failed:\n{run.stderr}\n{run.stdout}")
            self.assertIn("ALL_SERVER_LINK_UI_TESTS_PASSED", run.stdout)


if __name__ == "__main__":
    unittest.main()
