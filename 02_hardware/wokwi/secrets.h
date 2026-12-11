// secrets.h — WOKWI SIMULATION VERSION. Contains NO real secrets; safe to commit and to paste into wokwi.com.
// This is NOT the git-ignored firmware/soil_node/secrets.h used on the real board. Never paste real
// WiFi passwords, device keys or the real backend URL into a Wokwi project (Wokwi gateway traffic is monitored).
// Same macro names as firmware/soil_node/secrets.h.example so soil_node.ino compiles unchanged.
#pragma once

// Wokwi's virtual access point: open network, no password (docs.wokwi.com/guides/esp32-wifi)
#define WIFI_SSID      "Wokwi-GUEST"
#define WIFI_PASS      ""
#define WIFI_SSID_2    ""
#define WIFI_PASS_2    ""

#define DEVICE_ID      "soilnode-wokwi"
#define DEVICE_KEY     "not-a-real-key"
#define BLOCK_ID       "DEMO-A1"

// Backend placeholder. ".invalid" never resolves (RFC 2606), so every request fails fast and the
// firmware falls back to LOCAL mode (INTERFACES §4 thresholds on the device) — that is the test.
// The laptop backend (http://192.168...) is unreachable from Wokwi's public gateway, so it stays empty.
#define API_BASE       "https://sawitsense-backend.invalid"
#define API_BASE_LOCAL ""

// Not used (no TLS connection is ever made to the placeholder). Defined so the sketch compiles.
static const char ROOT_CA[] = "";

#define ALLOW_INSECURE_TLS 0
