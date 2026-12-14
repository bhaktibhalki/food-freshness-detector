// Real-Time Food Freshness Detector - Arduino UNO sketch
// Reads MQ135 (gas), DHT11 (temperature, humidity), shows values on an I2C LCD
// and prints one line per reading over serial:  gas,temperature,humidity
//
// Wiring: MQ135 AO -> A0 | DHT11 DATA -> D2 | LCD SDA -> A4, SCL -> A5
// Libraries (Arduino IDE > Library Manager): "DHT sensor library" (Adafruit),
// "Adafruit Unified Sensor", "LiquidCrystal I2C"

#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

#define MQ135_PIN A0
#define DHT_PIN 2
#define DHT_TYPE DHT11

DHT dht(DHT_PIN, DHT_TYPE);
LiquidCrystal_I2C lcd(0x27, 16, 2);   // change 0x27 if your LCD uses another address

void setup() {
  Serial.begin(9600);
  dht.begin();
  lcd.init();
  lcd.backlight();
  lcd.print("Freshness Check");
  delay(2000);
  lcd.clear();
}

void loop() {
  int gas = analogRead(MQ135_PIN);
  float temp = dht.readTemperature();
  float hum = dht.readHumidity();

  if (isnan(temp) || isnan(hum)) {
    lcd.clear();
    lcd.print("Sensor error");
    delay(2000);
    return;
  }

  // One CSV line per reading, read by collect_data.py and bridge.py
  Serial.print(gas);
  Serial.print(",");
  Serial.print(temp);
  Serial.print(",");
  Serial.println(hum);

  lcd.setCursor(0, 0);
  lcd.print("Gas:");
  lcd.print(gas);
  lcd.print("     ");
  lcd.setCursor(0, 1);
  lcd.print("T:");
  lcd.print(temp, 1);
  lcd.print(" H:");
  lcd.print(hum, 0);
  lcd.print("   ");

  delay(2000);   // one reading every 2 seconds
}
