#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>

namespace xiaozhi {

inline constexpr size_t kMinPreviewImageBytes = 24;
inline constexpr uint32_t kMaxPreviewImageDim = 1024;
inline constexpr uint64_t kMaxPreviewImagePixels = 480ULL * 320ULL * 2ULL;

inline bool HasNoControlChars(std::string_view value) {
    for (char ch : value) {
        const unsigned char uc = static_cast<unsigned char>(ch);
        if (uc < 0x20 || uc == 0x7F) {
            return false;
        }
    }
    return true;
}

inline bool StartsWithIgnoreCase(std::string_view value, std::string_view prefix) {
    if (value.size() < prefix.size()) {
        return false;
    }
    for (size_t i = 0; i < prefix.size(); ++i) {
        unsigned char a = static_cast<unsigned char>(value[i]);
        unsigned char b = static_cast<unsigned char>(prefix[i]);
        if (a >= 'A' && a <= 'Z') {
            a = static_cast<unsigned char>(a - 'A' + 'a');
        }
        if (b >= 'A' && b <= 'Z') {
            b = static_cast<unsigned char>(b - 'A' + 'a');
        }
        if (a != b) {
            return false;
        }
    }
    return true;
}

// Requires an http:// or https:// URL with a non-empty host and no CR/LF/control/whitespace chars.
inline bool IsValidHttpUrl(std::string_view url) {
    if (url.empty() || !HasNoControlChars(url)) {
        return false;
    }
    for (char ch : url) {
        if (ch == ' ') {
            return false;
        }
    }
    size_t host_start = 0;
    if (StartsWithIgnoreCase(url, "http://")) {
        host_start = 7;
    } else if (StartsWithIgnoreCase(url, "https://")) {
        host_start = 8;
    } else {
        return false;
    }
    if (host_start >= url.size()) {
        return false;
    }
    const char first_host_char = url[host_start];
    if (first_host_char == '/' || first_host_char == '?' || first_host_char == '#' ||
        first_host_char == ':') {
        return false;
    }
    return true;
}

// Extracts "http(s)://authority" from a validated HTTP(S) URL, or returns "" on invalid input.
inline std::string ExtractHttpOrigin(std::string_view url) {
    if (!IsValidHttpUrl(url)) {
        return "";
    }
    const size_t scheme_end = url.find("://");
    if (scheme_end == std::string_view::npos) {
        return "";
    }
    const size_t authority_start = scheme_end + 3;
    const size_t authority_end = url.find_first_of("/?#", authority_start);
    if (authority_end == std::string_view::npos) {
        return std::string(url);
    }
    if (authority_end == authority_start) {
        return "";
    }
    return std::string(url.substr(0, authority_end));
}

inline bool ValidateDecodedImageDimensions(uint32_t width, uint32_t height,
                                           std::string* error_out = nullptr) {
    if (width < 1 || height < 1) {
        if (error_out != nullptr) {
            *error_out = "image dimensions must be >= 1x1";
        }
        return false;
    }
    if (width > kMaxPreviewImageDim || height > kMaxPreviewImageDim) {
        if (error_out != nullptr) {
            *error_out = "image dimensions exceed 1024x1024 (" + std::to_string(width) + "x" +
                         std::to_string(height) + ")";
        }
        return false;
    }
    const uint64_t pixels = static_cast<uint64_t>(width) * static_cast<uint64_t>(height);
    if (pixels > kMaxPreviewImagePixels) {
        if (error_out != nullptr) {
            *error_out = "image pixel count exceeds limit (" + std::to_string(width) + "x" +
                         std::to_string(height) + ")";
        }
        return false;
    }
    return true;
}

inline uint32_t ReadBigEndianU32(const uint8_t* p) {
    return (static_cast<uint32_t>(p[0]) << 24) | (static_cast<uint32_t>(p[1]) << 16) |
           (static_cast<uint32_t>(p[2]) << 8) | static_cast<uint32_t>(p[3]);
}

// Guards against < 24 B heap over-read in lv_lodepng and rejects PNG decompression bombs
// (e.g. 4096x4096 PNGs) before LVGL ever attempts header or pixel decoding.
inline bool ValidatePreviewImageHeader(const uint8_t* data, size_t size,
                                       std::string* error_out = nullptr) {
    if (data == nullptr || size < kMinPreviewImageBytes) {
        if (error_out != nullptr) {
            *error_out = "image payload smaller than 24 bytes";
        }
        return false;
    }
    static constexpr uint8_t kPngSig[8] = {0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A};
    bool is_png = true;
    for (size_t i = 0; i < sizeof(kPngSig); ++i) {
        if (data[i] != kPngSig[i]) {
            is_png = false;
            break;
        }
    }
    if (!is_png) {
        return true;
    }
    const uint32_t ihdr_len = ReadBigEndianU32(data + 8);
    if (ihdr_len < 13 || data[12] != 'I' || data[13] != 'H' || data[14] != 'D' ||
        data[15] != 'R') {
        if (error_out != nullptr) {
            *error_out = "invalid PNG IHDR chunk";
        }
        return false;
    }
    const uint32_t width = ReadBigEndianU32(data + 16);
    const uint32_t height = ReadBigEndianU32(data + 20);
    return ValidateDecodedImageDimensions(width, height, error_out);
}

}  // namespace xiaozhi
