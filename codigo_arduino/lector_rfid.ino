#include <SPI.h>
#include <MFRC522.h>

#define RST_PIN 9
#define SS_PIN 10

MFRC522 mfrc522(SS_PIN, RST_PIN);

void setup() {
  Serial.begin(9600);
  SPI.begin();
  mfrc522.PCD_Init();
  Serial.println("--- Lector RC522 Listo ---");
  Serial.println("Acerque una tarjeta para obtener su UID:");
}

void loop() {
  if (mfrc522.PICC_IsNewCardPresent() && mfrc522.PICC_ReadCardSerial()) {
    Serial.print("UID (HEX):");
    
    // Imprime el UID en formato hexadecimal
    unsigned long uidValue = 0;
    for (byte i = 0; i < mfrc522.uid.size; i++) {
      Serial.print(mfrc522.uid.uidByte[i] < 0x10 ? " 0" : " ");
      Serial.print(mfrc522.uid.uidByte[i], HEX);
      uidValue = (uidValue << 8) | mfrc522.uid.uidByte[i];
    }
    
    // Imprime el UID como un valor largo simple para mapeo
    Serial.print(" -> Valor Decimal Largo: ");
    Serial.println(uidValue);

    Serial.println("---------------------------------");
    
    mfrc522.PICC_HaltA();
    mfrc522.PCD_StopCrypto1();
  }
}