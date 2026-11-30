#include <Arduino.h>
#include <ArduinoJson.h>
#include <DallasTemperature.h>
#include <OneWire.h>
#include <esp_system.h>
#include <math.h>

#include "nomoyra_config.h"

namespace {

constexpr const char* kFrameVersion = "nomoyra.esp32.raw.v1";
OneWire oneWire(NOMOYRA_ONEWIRE_GPIO);
DallasTemperature temperatureBus(&oneWire);
DeviceAddress temperatureAddress{};
bool sensorAvailable = false;
String bootId;
uint32_t sequenceNumber = 0;
uint32_t lastSampleMs = 0;

String makeUuidV4() {
    uint8_t bytes[16];
    esp_fill_random(bytes, sizeof(bytes));
    bytes[6] = static_cast<uint8_t>((bytes[6] & 0x0F) | 0x40);
    bytes[8] = static_cast<uint8_t>((bytes[8] & 0x3F) | 0x80);

    char result[37];
    snprintf(
        result, sizeof(result),
        "%02x%02x%02x%02x-%02x%02x-%02x%02x-%02x%02x-%02x%02x%02x%02x%02x%02x",
        bytes[0], bytes[1], bytes[2], bytes[3],
        bytes[4], bytes[5], bytes[6], bytes[7],
        bytes[8], bytes[9], bytes[10], bytes[11],
        bytes[12], bytes[13], bytes[14], bytes[15]
    );
    return String(result);
}

String addressToString(const DeviceAddress& address) {
    char result[3 * 8];
    size_t offset = 0;
    for (size_t index = 0; index < 8; ++index) {
        const int written = snprintf(
            result + offset, sizeof(result) - offset,
            index == 0 ? "%02X" : "-%02X",
            address[index]
        );
        if (written <= 0) {
            return String();
        }
        offset += static_cast<size_t>(written);
    }
    return String(result);
}

void emitFrame(const char* status, float temperatureC) {
    JsonDocument frame;
    frame["frame_version"] = kFrameVersion;
    frame["boot_id"] = bootId;
    frame["sequence_number"] = sequenceNumber++;
    frame["uptime_ms"] = static_cast<uint32_t>(millis());
    frame["sensor_model"] = "DS18B20";
    frame["sensor_address"] = sensorAvailable ? addressToString(temperatureAddress) : "";
    frame["sensor_status"] = status;

    if (strcmp(status, "OK") == 0 && isfinite(temperatureC)) {
        frame["temperature_c"] = temperatureC;
    }

    serializeJson(frame, Serial);
    Serial.write('\n');
    Serial.flush();
}

void sampleTemperature() {
    if (!sensorAvailable) {
        emitFrame("DISCONNECTED", NAN);
        return;
    }

    temperatureBus.requestTemperatures();
    const float value = temperatureBus.getTempC(temperatureAddress);
    if (!isfinite(value) || value == DEVICE_DISCONNECTED_C ||
        value < -55.0F || value > 125.0F) {
        emitFrame("DISCONNECTED", NAN);
        return;
    }

    emitFrame("OK", value);
}

} // namespace

void setup() {
    Serial.begin(NOMOYRA_SERIAL_BAUD);
    delay(1200);

    bootId = makeUuidV4();
    temperatureBus.begin();
    temperatureBus.setResolution(NOMOYRA_DS18B20_RESOLUTION_BITS);
    temperatureBus.setWaitForConversion(true);
    sensorAvailable = temperatureBus.getDeviceCount() > 0 &&
                      temperatureBus.getAddress(temperatureAddress, 0);

    lastSampleMs = millis();
    sampleTemperature();
}

void loop() {
    const uint32_t now = millis();
    if (static_cast<uint32_t>(now - lastSampleMs) >= NOMOYRA_SAMPLE_PERIOD_MS) {
        lastSampleMs = now;
        sampleTemperature();
    }
    delay(10);
}
