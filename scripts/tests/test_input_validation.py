import os
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEADER = ROOT / "main/input_validation.h"
CXX_CMD = shlex.split(os.environ.get("CXX", "c++"))

HARNESS = r"""
#include <cassert>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>
#include "input_validation.h"

static std::vector<uint8_t> MakePngHeader(uint32_t width, uint32_t height,
                                          uint32_t ihdr_len = 13,
                                          const char* tag = "IHDR") {
    std::vector<uint8_t> buf(33, 0);
    const uint8_t sig[8] = {0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A};
    std::memcpy(buf.data(), sig, 8);
    buf[8] = static_cast<uint8_t>((ihdr_len >> 24) & 0xFF);
    buf[9] = static_cast<uint8_t>((ihdr_len >> 16) & 0xFF);
    buf[10] = static_cast<uint8_t>((ihdr_len >> 8) & 0xFF);
    buf[11] = static_cast<uint8_t>(ihdr_len & 0xFF);
    std::memcpy(buf.data() + 12, tag, 4);
    buf[16] = static_cast<uint8_t>((width >> 24) & 0xFF);
    buf[17] = static_cast<uint8_t>((width >> 16) & 0xFF);
    buf[18] = static_cast<uint8_t>((width >> 8) & 0xFF);
    buf[19] = static_cast<uint8_t>(width & 0xFF);
    buf[20] = static_cast<uint8_t>((height >> 24) & 0xFF);
    buf[21] = static_cast<uint8_t>((height >> 16) & 0xFF);
    buf[22] = static_cast<uint8_t>((height >> 8) & 0xFF);
    buf[23] = static_cast<uint8_t>(height & 0xFF);
    return buf;
}

int main() {
    using namespace xiaozhi;

    // 1. Control character filtering
    assert(HasNoControlChars("token-abc_123.XYZ"));
    assert(!HasNoControlChars("abc\r\nX-Injected: 1"));
    assert(!HasNoControlChars("abc\ndef"));
    assert(!HasNoControlChars("abc\rdef"));
    assert(!HasNoControlChars("abc\tdef"));
    assert(!HasNoControlChars(std::string_view("abc\0def", 7)));
    assert(!HasNoControlChars("abc\x7f"));

    // 2. HTTP(S) URL validation
    assert(IsValidHttpUrl("http://example.invalid:4411/xiaozhi/ota/"));
    assert(IsValidHttpUrl("https://example.com/firmware.bin?v=1"));
    assert(IsValidHttpUrl("HTTP://HOST/path"));
    assert(!IsValidHttpUrl(""));
    assert(!IsValidHttpUrl("ftp://example.com/file.bin"));
    assert(!IsValidHttpUrl("file:///etc/passwd"));
    assert(!IsValidHttpUrl("javascript:alert(1)"));
    assert(!IsValidHttpUrl("http://"));
    assert(!IsValidHttpUrl("https:///path"));
    assert(!IsValidHttpUrl("http://:4411/path"));
    assert(!IsValidHttpUrl("http://example.com/a b"));
    assert(!IsValidHttpUrl("http://example.com/a\r\nHost: evil"));

    // 3. Origin extraction for MuteController
    assert(ExtractHttpOrigin("http://voice.invalid:4411/xiaozhi/vision") ==
           "http://voice.invalid:4411");
    assert(ExtractHttpOrigin("https://host.example/a/b?x=1") == "https://host.example");
    assert(ExtractHttpOrigin("http://host.example:8080") == "http://host.example:8080");
    assert(ExtractHttpOrigin("http://host.example:8080?q=1") == "http://host.example:8080");
    assert(ExtractHttpOrigin("ws://host.example:4410/ws").empty());
    assert(ExtractHttpOrigin("file:///tmp/x").empty());
    assert(ExtractHttpOrigin("http://host.example:4411\r\nEvil: 1/vision").empty());
    assert(ExtractHttpOrigin("http:///no-host").empty());

    // 4. Preview image header & PNG bomb validation
    std::string err;
    uint8_t tiny[23] = {0};
    assert(!ValidatePreviewImageHeader(nullptr, 24, &err));
    assert(!ValidatePreviewImageHeader(tiny, sizeof(tiny), &err));

    auto ok_png = MakePngHeader(480, 320);
    assert(ValidatePreviewImageHeader(ok_png.data(), ok_png.size(), &err));

    auto ok_max_pixels = MakePngHeader(640, 480);  // 307,200 == 480*320*2
    assert(ValidatePreviewImageHeader(ok_max_pixels.data(), ok_max_pixels.size(), &err));

    auto bomb_png = MakePngHeader(4096, 4096);
    assert(!ValidatePreviewImageHeader(bomb_png.data(), bomb_png.size(), &err));

    auto too_wide = MakePngHeader(1025, 100);
    assert(!ValidatePreviewImageHeader(too_wide.data(), too_wide.size(), &err));

    auto too_many_pixels = MakePngHeader(800, 600);  // 480,000 > 307,200
    assert(!ValidatePreviewImageHeader(too_many_pixels.data(), too_many_pixels.size(), &err));

    auto zero_dim = MakePngHeader(0, 320);
    assert(!ValidatePreviewImageHeader(zero_dim.data(), zero_dim.size(), &err));

    auto bad_tag = MakePngHeader(480, 320, 13, "IDAT");
    assert(!ValidatePreviewImageHeader(bad_tag.data(), bad_tag.size(), &err));

    auto bad_ihdr_len = MakePngHeader(480, 320, 4, "IHDR");
    assert(!ValidatePreviewImageHeader(bad_ihdr_len.data(), bad_ihdr_len.size(), &err));

    // Non-PNG >= 24 bytes passes pre-check (then checked via ValidateDecodedImageDimensions)
    std::vector<uint8_t> jpeg_like(64, 0xFF);
    assert(ValidatePreviewImageHeader(jpeg_like.data(), jpeg_like.size(), &err));

    // 5. Decoded dimension checks
    assert(ValidateDecodedImageDimensions(1, 1, &err));
    assert(ValidateDecodedImageDimensions(480, 320, &err));
    assert(ValidateDecodedImageDimensions(1024, 300, &err));
    assert(!ValidateDecodedImageDimensions(0, 10, &err));
    assert(!ValidateDecodedImageDimensions(10, 0, &err));
    assert(!ValidateDecodedImageDimensions(1025, 10, &err));
    assert(!ValidateDecodedImageDimensions(641, 480, &err));

    std::cout << "ALL_INPUT_VALIDATION_TESTS_PASSED\n";
    return 0;
}
"""


class TestInputValidation(unittest.TestCase):
    @unittest.skipUnless(CXX_CMD and shutil.which(CXX_CMD[0]), "requires a host C++ compiler")
    def test_input_validation_helpers(self):
        self.assertTrue(HEADER.is_file(), f"missing {HEADER}")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "test_input_validation.cc"
            exe = Path(tmp) / "test_input_validation"
            src.write_text(HARNESS, encoding="utf-8")
            compile_cmd = CXX_CMD + [
                "-std=c++17", "-Wall", "-Wextra", "-Werror",
                f"-I{HEADER.parent}", str(src), "-o", str(exe),
            ]
            res = subprocess.run(compile_cmd, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, msg=f"compile failed:\n{res.stderr}")
            run = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, msg=f"run failed:\n{run.stderr}\n{run.stdout}")
            self.assertIn("ALL_INPUT_VALIDATION_TESTS_PASSED", run.stdout)


if __name__ == "__main__":
    unittest.main()
