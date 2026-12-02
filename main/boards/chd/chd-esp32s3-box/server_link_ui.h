#ifndef CHD_SERVER_LINK_UI_H_
#define CHD_SERVER_LINK_UI_H_

#include <cstdint>

namespace chd {

// Three-state visual summary for the top-bar "Hermes" link indicator:
//   - kOnline:  active 4410 WebSocket voice session is up ("在线", breathing green dot)
//   - kStandby: Wi-Fi is up and the 4411 HTTP control service confirmed a recent sync,
//               while the 4410 WS is closed in idle standby ("待机", steady green dot)
//   - kOffline: Wi-Fi is down or neither WS nor HTTP control service is reachable ("离线", gray dot)
enum class ServerLinkVisual : uint8_t {
    kOffline = 0,
    kStandby = 1,
    kOnline = 2,
};

inline ServerLinkVisual ResolveServerLinkVisual(bool wifi_connected,
                                                bool ws_link_up,
                                                bool control_server_synced) {
    if (ws_link_up) {
        return ServerLinkVisual::kOnline;
    }
    if (wifi_connected && control_server_synced) {
        return ServerLinkVisual::kStandby;
    }
    return ServerLinkVisual::kOffline;
}

inline const char* ServerLinkText(ServerLinkVisual state) {
    switch (state) {
        case ServerLinkVisual::kOnline:
            return "在线";
        case ServerLinkVisual::kStandby:
            return "待机";
        case ServerLinkVisual::kOffline:
        default:
            return "离线";
    }
}

inline uint32_t ServerLinkDotColor(ServerLinkVisual state) {
    switch (state) {
        case ServerLinkVisual::kOnline:
        case ServerLinkVisual::kStandby:
            return 0x30D158;  // green: reachable (breathing only when kOnline)
        case ServerLinkVisual::kOffline:
        default:
            return 0x8A8F8D;  // muted gray
    }
}

inline uint32_t ServerLinkTextColor(ServerLinkVisual state) {
    switch (state) {
        case ServerLinkVisual::kOnline:
        case ServerLinkVisual::kStandby:
            return 0x202B2D;  // dark ink
        case ServerLinkVisual::kOffline:
        default:
            return 0x8A8F8D;  // muted gray
    }
}

inline bool ServerLinkDotBreathing(ServerLinkVisual state) {
    return state == ServerLinkVisual::kOnline;
}

inline uint8_t ServerLinkAvatarOpacity(ServerLinkVisual state, bool muted) {
    if (muted) {
        return 77;  // ~30%
    }
    switch (state) {
        case ServerLinkVisual::kOnline:
            return 255;  // LV_OPA_COVER
        case ServerLinkVisual::kStandby:
            return 204;  // ~80%, ready in standby
        case ServerLinkVisual::kOffline:
        default:
            return 102;  // ~40%
    }
}

}  // namespace chd

#endif  // CHD_SERVER_LINK_UI_H_
