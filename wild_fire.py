import network
import urequests
from machine import Pin
from time import sleep_ms

# Wi-Fi credentials
SSID = "ABC"
PASSWORD = "00000000"

# Firebase URL (must end with .json)
FIREBASE_URL = "https://wildfiremonitoring-default-rtdb.firebaseio.com/wildfirestatus.json"

# Setup pins
flame_A = Pin(34, Pin.IN)
flame_B = Pin(35, Pin.IN)
flame_C = Pin(32, Pin.IN)
flame_D = Pin(33, Pin.IN)
buzzer = Pin(25, Pin.OUT)

# Connect to Wi-Fi
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(SSID, PASSWORD)
        retry = 0
        while not wlan.isconnected() and retry < 20:
            print(".", end="")
            sleep_ms(500)
            retry += 1
    if wlan.isconnected():
        print("\nConnected to Wi-Fi:", wlan.ifconfig())
    else:
        print("\nFailed to connect to Wi-Fi.")

# Get fire status
def get_status(sensor):
    return "Fire" if sensor.value() == 0 else "No Fire"

# Activate buzzer if fire
def check_buzzer(data):
    if "Fire Detected" in data.values():
        buzzer.value(1)
    else:
        buzzer.value(0)

# Upload status to Firebase
def upload_status():
    data = {
        "zone_A": get_status(flame_A),
        "zone_B": get_status(flame_B),
        "zone_C": get_status(flame_C),
        "zone_D": get_status(flame_D)
    }
    print("Sensor Readings:", data)

    try:
        response = urequests.patch(FIREBASE_URL, json=data)
        print("Firebase Response:", response.text)
        response.close()
    except Exception as e:
        print("Error uploading:", e)

    check_buzzer(data)

# Main code
print("Starting Wildfire Detection...")
connect_wifi()

while True:
    upload_status()
    sleep_ms(500)
