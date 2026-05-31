#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <SPI.h> 
#include <MFRC522.h> 

// --- DEFINICIONES DE PINES RC522 ---
#define RST_PIN 9 // Pin Reset
#define SS_PIN 10 // Pin Slave Select (SDA)
MFRC522 mfrc522(SS_PIN, RST_PIN);

// --- LCD I2C ---
LiquidCrystal_I2C lcd(0x27, 16, 2);

// --- VARIABLES JSON y ESTADO ---
String incoming = ""; 
float km = 0;
String ordenStr = ""; 
bool requestSent = false; 

// Mapeo de UID de tarjetas a tienda_ids
const unsigned long UID_TARJETA_1 = 3862050974UL; // E6 32 38 9E -> [1,2,3,4,5]
const unsigned long UID_TARJETA_2 = 3561329929UL; // D4 45 95 09 -> [4,5]

// --- Función de Utilidad: Convertir UID a Long ---
unsigned long getUidValue() {
  unsigned long uidValue = 0;
  for (byte i = 0; i < mfrc522.uid.size; i++) {
    uidValue = (uidValue << 8) | mfrc522.uid.uidByte[i];
  }
  return uidValue;
}

// --- Función para Enviar la Petición JSON ---
void sendRequest(String tiendaIds) {
  String json = "{\"tienda_ids\":[" + tiendaIds + "],\"fecha_planeada\":\"2025-11-24T16:14:14Z\",\"start_location\":{\"latitud\":5.0656,\"longitud\":-75.5047}}";
  
  Serial.println(json);
  
  requestSent = true;
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("IDs: ");
  lcd.print(tiendaIds);
  lcd.setCursor(0, 1);
  lcd.print("PETICION ENVIADA!");
}

// --- FUNCIÓN DE SCROLL HORIZONTAL MEJORADA ---
void scroll_orden(String text, int row, int cycles) {
  // Limpia la fila antes de comenzar
  lcd.setCursor(0, row);
  lcd.print("                "); // 16 espacios para limpiar
  
  if (text.length() <= 16) {
    // Si el texto cabe, solo lo muestra centrado o alineado a la izquierda
    lcd.setCursor(0, row);
    lcd.print(text);
    delay(2000); // Muestra por 2 segundos si no necesita scroll
  } else {
    // Necesita scroll
    int scrollSteps = text.length() - 16;
    
    // Repite el scroll el número de veces especificado
    for (int cycle = 0; cycle < cycles; cycle++) {
      // Muestra el inicio
      lcd.setCursor(0, row);
      lcd.print(text.substring(0, 16));
      delay(1000);

      // Scroll hacia la derecha
      for (int i = 1; i <= scrollSteps; i++) {
        lcd.setCursor(0, row);
        lcd.print(text.substring(i, i + 16));
        delay(300); // Velocidad del scroll
      }
      
      // Pausa al final
      delay(1000);
      
      // Scroll de vuelta (opcional, hace el efecto más suave)
      if (cycle < cycles - 1) { // No hace el scroll de vuelta en el último ciclo
        for (int i = scrollSteps - 1; i >= 0; i--) {
          lcd.setCursor(0, row);
          lcd.print(text.substring(i, i + 16));
          delay(300);
        }
      }
    }
    
    // Deja el texto en la posición inicial al final
    lcd.setCursor(0, row);
    lcd.print(text.substring(0, 16));
  }
}


void setup() {
  Serial.begin(9600);
  SPI.begin();        
  mfrc522.PCD_Init(); 
  delay(2000);

  lcd.init();
  lcd.backlight();
  lcd.clear();
  
  lcd.setCursor(0, 0);
  lcd.print("RC522 Listo");
  lcd.setCursor(0, 1);
  lcd.print("Acerque Tarjeta...");
}

void loop() {
  // PARTE 1: LECTOR RC522
  if (!requestSent) {
    if (mfrc522.PICC_IsNewCardPresent() && mfrc522.PICC_ReadCardSerial()) {
      unsigned long currentUid = getUidValue();
      String idsToSend = "";

      if (currentUid == UID_TARJETA_1) {
        idsToSend = "1,2,3,4,5";
      } else if (currentUid == UID_TARJETA_2) {
        idsToSend = "4,5";
      }

      if (idsToSend.length() > 0) {
        while(Serial.available()) {
          Serial.read();
        }
        sendRequest(idsToSend); 
      } else {
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Tarjeta NO Valida");
        delay(2000);
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Acerque Tarjeta...");
      }
      
      mfrc522.PICC_HaltA();
      mfrc522.PCD_StopCrypto1();
    }
  }

  // PARTE 2: PROCESAMIENTO DE RESPUESTA SERIAL
  if (requestSent) {
    while (Serial.available()) {
      char c = Serial.read();
      incoming += c;

      if (c == '}') {
        
        // --- Extracción de Datos JSON ---
        int kmIndex = incoming.indexOf("\"km\":");
        if (kmIndex != -1) {
          km = incoming.substring(kmIndex + 5).toFloat();
        }

        int ordenIndex = incoming.indexOf("\"orden\":");
        if (ordenIndex != -1) {
          int start = incoming.indexOf('[', ordenIndex);
          int end = incoming.indexOf(']', ordenIndex);
          ordenStr = incoming.substring(start + 1, end);
        }
        
        // --- Pantalla de Resultados ---
        lcd.clear();
        
        // Fila 0: Distancia KM (fija)
        lcd.setCursor(0, 0);
        lcd.print("KM: ");
        lcd.print(km, 2); 

        // Fila 1: Orden con scroll (si es necesario)
        String displayOrden = "Orden: " + ordenStr;
        
        // Llamada a scroll con 2 ciclos completos
        scroll_orden(displayOrden, 1, 2); 

        // Pausa final antes de resetear
        delay(2000);
        
        // Limpiar y Resetear
        incoming = "";
        requestSent = false; 
        
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Listo!");
        lcd.setCursor(0, 1);
        lcd.print("Acerque Tarjeta...");
        delay(1000);
        
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Acerque Tarjeta...");
      }
    }
  }
}