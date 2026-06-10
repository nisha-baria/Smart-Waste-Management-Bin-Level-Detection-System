import time
import random
import csv
import os
import requests
from datetime import datetime

# ==================== CONFIGURATION ====================
THINGSPEAK_API_KEY = "YOUR_THINGSPEAK_WRITE_API_KEY" 

BIN_HEIGHT = 30.0  
CRITICAL_THRESHOLD = 80.0  
CSV_FILE_PATH = "../reports/waste_logs.csv" 
# =======================================================

os.makedirs(os.path.dirname(CSV_FILE_PATH), exist_ok=True)

def initialize_csv():
    if not os.path.exists(CSV_FILE_PATH):
        with open(CSV_FILE_PATH, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([
                "Timestamp", 
                "Measured Distance (cm)", 
                "Fill Percentage (%)", 
                "Temperature (°C)", 
                "Humidity (%)", 
                "Status", 
                "Alert Triggered"
            ])
        print(f"📁 New excel file has been created: {CSV_FILE_PATH}")

def run_simulation():
    print("==========================================================")
    print("   🌐 SMART WASTE MANAGEMENT SYSTEM - VIRTUAL SIMULATOR   ")
    print("==========================================================")
    
    initialize_csv()
    
    current_waste_height = 2.0  
    
    try:
        while True:
            increment = random.uniform(0.5, 3.5)
            current_waste_height += increment
            
            if current_waste_height >= BIN_HEIGHT:
                current_waste_height = 2.0
                time.sleep(3)
                continue
                
            measured_distance = BIN_HEIGHT - current_waste_height
            
            fill_percentage = (current_waste_height / BIN_HEIGHT) * 100.0
            
            temperature = round(random.uniform(28.0, 42.0), 1) 
            humidity = round(random.uniform(40.0, 85.0), 1)    
            
            if fill_percentage < 50.0:
                status = "Empty"
                alert_active = "No"
            elif 50.0 <= fill_percentage < CRITICAL_THRESHOLD:
                status = "Half Full"
                alert_active = "No"
            else:
                status = "CRITICAL - FULL"
                alert_active = "Yes"
                
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            print(f"[{timestamp}]")
            print(f"   📊 Fill: {fill_percentage:.1f}% | Dist: {measured_distance:.1f}cm | Status: {status}")
            print(f"   🌡️ Temp: {temperature}°C | Humidity: {humidity}% | Alert: {alert_active}")
            print("-" * 55)
            
            with open(CSV_FILE_PATH, mode='a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow([
                    timestamp, 
                    f"{measured_distance:.2f}", 
                    f"{fill_percentage:.2f}", 
                    temperature, 
                    humidity, 
                    status, 
                    alert_active
                ])
                
            if THINGSPEAK_API_KEY != "YOUR_THINGSPEAK_WRITE_API_KEY" and THINGSPEAK_API_KEY.strip() != "":
                # Field 1 = Distance, Field 2 = Fill Percentage, Field 3 = Temp, Field 4 = Humidity
                url = (f"https://api.thingspeak.com/update?api_key={THINGSPEAK_API_KEY}"
                       f"&field1={measured_distance:.2f}&field2={fill_percentage:.2f}"
                       f"&field3={temperature}&field4={humidity}")
                try:
                    response = requests.get(url, timeout=5)
                    if response.status_code == 200 and response.text != "0":
                        print("☁️ [Cloud] Data has been uploaded on the ThingSpeak succesfully!")
                    else:
                        print("☁️ [Cloud Warning] Data skipped due to dashboard upload limit (15 second)")
                except requests.exceptions.RequestException:
                    print("⚠️ [Network Error] Internet connection problem or ThingSpeak down")

            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n🛑 Simulation has been closed by the user. Data has been saved successully")

if __name__ == "__main__":
    run_simulation()