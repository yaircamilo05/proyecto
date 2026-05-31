/*
 * Arduino RFID Reader Example
 * 
 * Este código lee una tarjeta RFID y envía los datos al servidor FastAPI
 * que luego transmite la ruta a la aplicación Vue mediante WebSocket
 * 
 * Hardware requerido:
 * - Arduino (Uno, Mega, ESP32, ESP8266, etc.)
 * - Módulo RFID RC522
 * - Conexión WiFi (ESP32/ESP8266) o Ethernet Shield
 * 
 * Librerías necesarias:
 * - MFRC522 (para lector RFID)
 * - WiFi o Ethernet (según tu hardware)
 * - ArduinoJson (para construir JSON)
 */

#include <SPI.h>
#include <MFRC522.h>

// Para ESP32/ESP8266 con WiFi
#include <WiFi.h>
#include <HTTPClient.h>

// Para Arduino con Ethernet Shield, usa en su lugar:
// #include <Ethernet.h>

// Configuración RFID
#define RST_PIN         22    // Pin RST del RC522
#define SS_PIN          21    // Pin SDA del RC522

MFRC522 mfrc522(SS_PIN, RST_PIN);

// Configuración WiFi
const char* ssid = "TU_WIFI";
const char* password = "TU_PASSWORD";

// URL del servidor FastAPI
const char* serverUrl = "http://TU_IP:3000/rfid/read";

void setup() {
  Serial.begin(115200);
  
  // Inicializar SPI
  SPI.begin();
  
  // Inicializar lector RFID
  mfrc522.PCD_Init();
  Serial.println("Lector RFID inicializado");
  Serial.println("Acerca una tarjeta...");
  
  // Conectar a WiFi
  WiFi.begin(ssid, password);
  Serial.print("Conectando a WiFi");
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println();
  Serial.println("WiFi conectado!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  // Buscar nuevas tarjetas
  if (!mfrc522.PICC_IsNewCardPresent()) {
    return;
  }
  
  // Seleccionar tarjeta
  if (!mfrc522.PICC_ReadCardSerial()) {
    return;
  }
  
  // Leer UID de la tarjeta
  String rfidData = "";
  for (byte i = 0; i < mfrc522.uid.size; i++) {
    rfidData += String(mfrc522.uid.uidByte[i] < 0x10 ? "0" : "");
    rfidData += String(mfrc522.uid.uidByte[i], HEX);
  }
  rfidData.toUpperCase();
  
  Serial.println("=================================");
  Serial.print("Tarjeta detectada: ");
  Serial.println(rfidData);
  
  // Enviar al servidor
  sendToServer(rfidData);
  
  // Detener lectura
  mfrc522.PICC_HaltA();
  
  // Pequeña pausa antes de leer otra tarjeta
  delay(2000);
}

void sendToServer(String rfidData) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");
    
    // Construir JSON
    // Puedes agregar product_id o route_id si los conoces
    String jsonPayload = "{\"rfid_data\":\"" + rfidData + "\"";
    
    // Ejemplo: si quieres mostrar una ruta específica
    // jsonPayload += ",\"route_id\":1";
    
    // Ejemplo: si la tarjeta está asociada a un producto
    // jsonPayload += ",\"product_id\":5";
    
    jsonPayload += "}";
    
    Serial.print("Enviando: ");
    Serial.println(jsonPayload);
    
    int httpResponseCode = http.POST(jsonPayload);
    
    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.print("Respuesta del servidor (");
      Serial.print(httpResponseCode);
      Serial.print("): ");
      Serial.println(response);
    } else {
      Serial.print("Error en la petición: ");
      Serial.println(httpResponseCode);
    }
    
    http.end();
  } else {
    Serial.println("WiFi desconectado!");
  }
}
