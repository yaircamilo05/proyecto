import serial
import requests
import json
import time

# --- CONFIGURACIÓN ---
PUERTO_SERIAL = '/dev/cu.usbmodem11101'  # Ajustar si cambia
BAUD_RATE = 9600
API_URL = "http://localhost:8000/routes/optimal"
RFID_WEBHOOK_URL = "http://localhost:8000/rfid/read"  # Endpoint para notificar al WebSocket

def serial_bridge():
    try:
        ser = serial.Serial(PUERTO_SERIAL, BAUD_RATE, timeout=1)
        time.sleep(2)
        print(f"✅ Serial abierto en {PUERTO_SERIAL}")

        while True:
            if ser.in_waiting > 0:
                raw_data = ser.readline().decode('utf-8', errors='ignore').strip()
                print(f"📥 Del Arduino: {raw_data}")

                # Verificación mínima para asegurar mensaje completo
                if not raw_data.startswith("{") or not raw_data.endswith("}"):
                    print("⚠️ JSON incompleto ignorado")
                    continue

                try:
                    payload = json.loads(raw_data)

                    print(f"🌍 POST → {API_URL}")
                    response = requests.post(API_URL, json=payload, timeout=10)
                    response.raise_for_status()

                    api_response = response.json()

                    # ✅ EXTRAEMOS SOLO LO NECESARIO PARA ARDUINO
                    result = {
                        "km": api_response.get("distancia_km", 0),
                        "orden": api_response.get("orden_optimo", [])
                    }

                    to_send = json.dumps(result)
                    ser.write((to_send + "\n").encode('utf-8'))
                    print(f"✅ Enviado al Arduino: {to_send}")
                    
                    # 🚀 ENVIAR DATOS AL FRONTEND VÍA WEBSOCKET
                    try:
                        # Preparar payload para el endpoint RFID que transmite via WebSocket
                        rfid_payload = {
                            "rfid_data": payload.get("rfid_uid", "UNKNOWN"),  # UID de la tarjeta RFID
                            "route_id": api_response.get("id")  # ID de la ruta creada
                        }
                        
                        print(f"📡 Notificando al WebSocket → {RFID_WEBHOOK_URL}")
                        ws_response = requests.post(RFID_WEBHOOK_URL, json=rfid_payload, timeout=5)
                        
                        if ws_response.status_code == 200:
                            print(f"✅ Frontend notificado exitosamente")
                        else:
                            print(f"⚠️ Frontend respondió con código {ws_response.status_code}")
                            
                    except requests.exceptions.RequestException as e:
                        print(f"⚠️ Error notificando al frontend (WebSocket): {e}")
                        # No interrumpimos el flujo, el Arduino ya recibió su respuesta

                except json.JSONDecodeError:
                    print("❌ No es JSON válido")
                except requests.exceptions.RequestException as e:
                    print(f"❌ Error HTTP: {e}")
                    ser.write('{"km":0,"orden":[]}\n'.encode('utf-8'))

    except serial.SerialException as e:
        print(f"❌ Error abriendo serial: {e}")
        print("👉 Verifica que Arduino no esté siendo usado por el IDE")

    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("🔌 Serial cerrado")

if __name__ == '__main__':
    serial_bridge()
