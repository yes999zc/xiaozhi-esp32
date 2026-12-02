import os
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEADER = ROOT / "main/boards/chd/chd-esp32s3-box/icm42607.h"
CXX_CMD = shlex.split(os.environ.get("CXX", "c++"))

HARNESS = r"""
#include <cassert>
#include <iostream>
#include "icm42607.h"

int main() {
    using namespace chd;

    // 1. Mode parsing & formatting
    ScreenRotationMode mode = ScreenRotationMode::kAuto;
    assert(ParseRotationMode("auto", &mode) && mode == ScreenRotationMode::kAuto);
    assert(ParseRotationMode("0", &mode) && mode == ScreenRotationMode::kFixed0);
    assert(ParseRotationMode("180", &mode) && mode == ScreenRotationMode::kFixed180);
    assert(!ParseRotationMode("90", &mode));
    assert(!ParseRotationMode("", &mode));
    assert(std::string(RotationModeToString(ScreenRotationMode::kAuto)) == "auto");
    assert(std::string(RotationModeToString(ScreenRotationMode::kFixed0)) == "0");
    assert(std::string(RotationModeToString(ScreenRotationMode::kFixed180)) == "180");

    // 2. Default when flat at boot stays at default_rotated_180 (true = 180)
    ScreenRotationController::Config cfg;
    cfg.vertical_axis = GravityAxis::kAxisX;
    cfg.rotated180_when_positive = true;
    cfg.tilt_threshold_mg = 500;
    cfg.debounce_samples = 3;
    cfg.default_rotated_180 = true;

    ScreenRotationController ctrl(cfg);
    assert(ctrl.rotated_180() == true);
    assert(ctrl.angle() == 180);
    // Flat sample (az = 1000 mg, ax = 80 mg) must not flip
    assert(ctrl.SeedFromAccel(80, 40, 1000) == false);
    assert(ctrl.angle() == 180);

    // 3. Boot seed with clear negative gravity immediately adopts 0 deg
    assert(ctrl.SeedFromAccel(-950, 20, 120) == true);
    assert(ctrl.angle() == 0);

    // 4. Auto-rotate debounce: requires 3 consecutive tilted samples to flip to 180
    assert(ctrl.UpdateAccel(800, 10, 100) == false);
    assert(ctrl.angle() == 0);
    assert(ctrl.UpdateAccel(820, 10, 100) == false);
    assert(ctrl.angle() == 0);
    // Flat sample interrupts debounce counter
    assert(ctrl.UpdateAccel(100, 20, 990) == false);
    assert(ctrl.angle() == 0);
    // Now 3 consecutive samples succeed on the 3rd
    assert(ctrl.UpdateAccel(810, 0, 100) == false);
    assert(ctrl.UpdateAccel(830, 0, 100) == false);
    assert(ctrl.UpdateAccel(850, 0, 100) == true);
    assert(ctrl.angle() == 180);

    // 5. Staying flat keeps 180
    for (int i = 0; i < 10; ++i) {
        assert(ctrl.UpdateAccel(120, -90, 980) == false);
        assert(ctrl.angle() == 180);
    }

    // 6. Locked 0 ignores positive gravity; locked 180 ignores negative gravity
    assert(ctrl.SetMode(ScreenRotationMode::kFixed0) == true);
    assert(ctrl.angle() == 0);
    for (int i = 0; i < 5; ++i) {
        assert(ctrl.UpdateAccel(980, 0, 0) == false);
        assert(ctrl.angle() == 0);
    }

    assert(ctrl.SetMode(ScreenRotationMode::kFixed180) == true);
    assert(ctrl.angle() == 180);
    for (int i = 0; i < 5; ++i) {
        assert(ctrl.UpdateAccel(-980, 0, 0) == false);
        assert(ctrl.angle() == 180);
    }

    // 7. Switching back to auto uses latest accel immediately (-980 -> 0 deg)
    assert(ctrl.SetMode(ScreenRotationMode::kAuto) == true);
    assert(ctrl.angle() == 0);

    // 8. Portrait (kAxisY) + inverted polarity
    ScreenRotationController::Config ycfg;
    ycfg.vertical_axis = GravityAxis::kAxisY;
    ycfg.rotated180_when_positive = false;
    ycfg.tilt_threshold_mg = 500;
    ycfg.debounce_samples = 2;
    ycfg.default_rotated_180 = false;
    ScreenRotationController yctrl(ycfg);
    assert(yctrl.angle() == 0);
    assert(yctrl.UpdateAccel(900, 0, 0) == false);  // X ignored when axis=Y
    assert(yctrl.UpdateAccel(0, -700, 0) == false);
    assert(yctrl.UpdateAccel(0, -750, 0) == true);
    assert(yctrl.angle() == 180);

    std::cout << "OK\n";
    return 0;
}
"""


class ChdRotationTests(unittest.TestCase):
    @unittest.skipUnless(CXX_CMD and shutil.which(CXX_CMD[0]), "requires a host C++ compiler")
    def test_screen_rotation_controller(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "test_rot.cc"
            exe = Path(tmp) / "test_rot"
            src.write_text(HARNESS, encoding="utf-8")
            subprocess.run(
                CXX_CMD + ["-std=c++20", "-Wall", "-Wextra", "-Werror",
                 f"-I{HEADER.parent}", str(src), "-o", str(exe)],
                check=True,
            )
            res = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
            self.assertEqual(res.stdout.strip(), "OK")


if __name__ == "__main__":
    unittest.main()
