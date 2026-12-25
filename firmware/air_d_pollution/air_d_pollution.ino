// Air D Pollution sensor node for the ESP32.
// Reads a DHT11 and an MQ135 about once a second, blinks an LED when a reading
// is outside the ideal range, and posts the readings to the Flask server.

#include <WiFi.h>
#include <HTTPClient.h>
#include <DHT.h>

#include "secrets.h"

#define DHT_PIN 19    // DHT11 data
#define DHT_TYPE DHT11
#define LED_PIN 22    // Warning LED
#define POWER_PIN 23  // Held high as a 3.3 V supply
#define GAS_PIN 34    // MQ135 analog output

// Keep these limits in step with conditions.py.
const float MIN_TEMPERATURE = 23.0;
const float MAX_TEMPERATURE = 35.0;
const float MIN_HUMIDITY = 50.0;
const float MAX_HUMIDITY = 88.0;
const int BAD_AIR_LEVEL = 50;

DHT dht(DHT_PIN, DHT_TYPE);

void setup() {
  Serial.begin(115200);
  dht.begin();
  pinMode(LED_PIN, OUTPUT);
  pinMode(POWER_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  digitalWrite(POWER_PIN, HIGH);

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("Connected to WiFi");
}

// Takes one second. The LED blinks twice when a warning is active.
void waitAndBlink(bool warning) {
  for (int i = 0; i < 2; i++) {
    digitalWrite(LED_PIN, warning ? HIGH : LOW);
    delay(250);
    digitalWrite(LED_PIN, LOW);
    delay(250);
  }
}

void sendReadings(float temperature, float humidity, int airQuality, const String& message) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi is not connected");
    return;
  }

  String body = "{\"temperature\":" + String(temperature, 2) +
                ",\"humidity\":" + String(humidity, 2) +
                ",\"air_quality\":" + String(airQuality) +
                ",\"message\":\"" + message + "\"}";

  HTTPClient http;
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");
  int status = http.POST(body);
  Serial.printf("POST status: %d\n", status);
  http.end();
}

void loop() {
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();
  // Relative gas level from 1 to 100. It is not a calibrated AQI or ppm value.
  int airQuality = map(analogRead(GAS_PIN), 0, 4095, 1, 100);

  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("Failed to read from the DHT11");
    delay(1000);
    return;
  }

  String message = "";
  if (temperature < MIN_TEMPERATURE) message += "Suhu udara rendah; ";
  if (temperature > MAX_TEMPERATURE) message += "Suhu udara tinggi; ";
  if (humidity < MIN_HUMIDITY) message += "Kelembapan udara rendah; ";
  if (humidity > MAX_HUMIDITY) message += "Kelembapan udara tinggi; ";
  if (airQuality >= BAD_AIR_LEVEL) message += "Kualitas udara buruk; ";

  Serial.printf("Temperature: %.1f C, humidity: %.1f %%, air quality: %d\n",
                temperature, humidity, airQuality);
  sendReadings(temperature, humidity, airQuality, message);
  waitAndBlink(message.length() > 0);
}
