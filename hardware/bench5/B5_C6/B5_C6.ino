// CHIMERA B5 | Arduino-ESP32 3.x | Espressif ESP32-C6-DevKitC-1 v1.2
// Sheet 15: IO18 -> divider -> noise. Sheet 16: divider -> IO0.
// This sketch is independent of the ESP-IDF voice. Power via USB only.
#include <Arduino.h>
#include "esp_timer.h"
#if !defined(CONFIG_IDF_TARGET_ESP32C6)
#error Select an ESP32-C6 board
#endif
constexpr int NOISE_PIN = 18, SCOPE_PIN = 0;
constexpr bool USE_NOISE = true, USE_SCOPE = true;
static esp_timer_handle_t noiseTimer;
static void tickNoise(void *) {
  static uint32_t x = 0x243f6a88;
  x ^= x << 13;
  x ^= x >> 17;
  x ^= x << 5;
  digitalWrite(NOISE_PIN, x & 1);
}
void setup() {
  Serial.begin(115200);
  if (USE_NOISE) {
    pinMode(NOISE_PIN, OUTPUT);
    digitalWrite(NOISE_PIN, LOW);
    esp_timer_create_args_t cfg = {};
    cfg.callback = &tickNoise;
    cfg.name = "noise";
    cfg.skip_unhandled_events = true;
    ESP_ERROR_CHECK(esp_timer_create(&cfg, &noiseTimer));
    ESP_ERROR_CHECK(esp_timer_start_periodic(noiseTimer, 125));
  }
  if (USE_SCOPE) {
    analogReadResolution(12);
    analogSetPinAttenuation(SCOPE_PIN, ADC_11db);
  }
}
void loop() {
  if (USE_SCOPE) {
    const uint32_t adc = analogReadMilliVolts(SCOPE_PIN);
    // Assumes nominal Rtop 10k, Rbottom 5.6k. Indicates loaded terminal voltage.
    Serial.printf("IN_mV:%lu\n", (unsigned long)((adc * 156u + 28u) / 56u));
  }
  delay(10);
}
