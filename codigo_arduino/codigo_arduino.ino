#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

// Variables
String incoming = "";
float km = 0;
String ordenStr = "";

void setup() {
  Serial.begin(9600);
  delay(2000);

  lcd.init();
  lcd.backlight();

  lcd.clear();  // ✅ LIMPIA LA PANTALLA

  lcd.setCursor(0, 0);
  lcd.print("ESP. RESPUESTA");

  lcd.setCursor(0, 1);
  lcd.print("Serial listo");

  // ✅ Enviar petición
  Serial.println("{\"tienda_ids\":[1,2],\"fecha_planeada\":\"2025-11-24T16:14:14Z\",\"start_location\":{\"latitud\":5.0314,\"longitud\":-75.4651}}");
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    incoming += c;

    // Cuando detectamos el final de un JSON
    if (c == '}') {

      // Mostrar en Serial
      Serial.print("JSON COMPLETO: ");
      Serial.println(incoming);

      // Extraer km
      int kmIndex = incoming.indexOf("\"km\":");
      if (kmIndex != -1) {
        km = incoming.substring(kmIndex + 5).toFloat();
      }

      // Extraer orden
      int ordenIndex = incoming.indexOf("\"orden\":");
      if (ordenIndex != -1) {
        int start = incoming.indexOf('[', ordenIndex);
        int end = incoming.indexOf(']', ordenIndex);
        ordenStr = incoming.substring(start + 1, end);
      }

      // ✅ Actualizar LCD
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("KM: ");
      lcd.print(km, 2);

      lcd.setCursor(0, 1);
      lcd.print("Orden: ");
      lcd.print(ordenStr);

      // Limpiar buffer
      incoming = "";
    }
  }
}

