/**
 * preamp-psu bring-up stub — safe power-on sequence for Radioberry preamp PSU.
 * ENABLE (GPIO4) stays low until DAC setpoint is written.
 *
 * I2C: SDA=21 SCL=22 — MCP4725 @ 0x60, INA219 @ 0x40
 *
 * Built locally with PlatformIO (`pio run -e esp32dev`). No cloud simulator.
 */
#include <Arduino.h>
#include <Wire.h>
#include <math.h>

static const int PIN_ENABLE = 4;
static const uint8_t ADDR_MCP4725 = 0x60;
static const uint8_t ADDR_INA219 = 0x40;

/** Map desired VADJ (V) → 12-bit DAC code using FB network inverse.
 *  VADJ = 1.23*(1 + R1/R2 + R1/R3) - (R1/R3)*VDAC
 *  VDAC = 3.3 * code / 4095
 */
static uint16_t vadj_to_dac(float vadj) {
  const float r1 = 22000.0f, r2 = 2700.0f, r3 = 47000.0f, vref = 1.23f;
  float vdac = (vref * (1.0f + r1 / r2 + r1 / r3) - vadj) * (r3 / r1);
  if (vdac < 0.0f)
    vdac = 0.0f;
  if (vdac > 3.3f)
    vdac = 3.3f;
  return (uint16_t)lroundf(vdac / 3.3f * 4095.0f);
}

static bool i2c_present(uint8_t addr) {
  Wire.beginTransmission(addr);
  return Wire.endTransmission() == 0;
}

static bool mcp4725_write(uint16_t code) {
  code &= 0x0FFF;
  Wire.beginTransmission(ADDR_MCP4725);
  Wire.write(0x40); // write DAC register, PD=normal
  Wire.write((code >> 4) & 0xFF);
  Wire.write((code & 0x0F) << 4);
  return Wire.endTransmission() == 0;
}

void setup() {
  pinMode(PIN_ENABLE, OUTPUT);
  digitalWrite(PIN_ENABLE, LOW); // VOUT off until setpoint ready
  Serial.begin(115200);
  delay(200);
  Serial.println("preamp-psu: boot ENABLE=0");

  // Target in preamp window; with current FB resistors this clamps to DAC rail (~10.3 V)
  const float target = 7.0f;
  uint16_t code = vadj_to_dac(target);
  Serial.printf("DAC code=%u for VADJ~%.2f V\n", code, target);

  Wire.begin(21, 22);
  bool dac_ok = i2c_present(ADDR_MCP4725);
  bool ina_ok = i2c_present(ADDR_INA219);
  Serial.printf("I2C MCP4725@0x60=%s INA219@0x40=%s\n",
                dac_ok ? "OK" : "MISS", ina_ok ? "OK" : "MISS");
  if (!dac_ok) {
    Serial.println("DAC missing — staying ENABLE=0");
    return;
  }
  mcp4725_write(code);

  delay(50);
  digitalWrite(PIN_ENABLE, HIGH);
  Serial.println("ENABLE=1 VOUT gated on");
}

void loop() {
  static uint32_t last;
  if (millis() - last > 2000) {
    last = millis();
    Serial.printf("heartbeat ENABLE=%d\n", digitalRead(PIN_ENABLE));
  }
}
