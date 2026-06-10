🔌 SMART WASTE MANAGEMENT - HARDWARE SCHEMATIC & WIRING

This document describes the physical wiring connections and hardware configuration using high-readability text schematics. This layout bypasses complex table structures to guarantee pixel-perfect rendering across all code editors and GitHub.

🎨 1. SYSTEM WIRING DIAGRAM (ASCII SCHEMATIC)

This schematic shows how the ESP32 pins are connected to the sensors, buzzer, and warning LED.

=================================================================================
                               ESP32 NodeMCU Board
=================================================================================
      +-------------------------------------------------------------------+
      |                                                                   |
      |   [VIN / 5V] -------------------------------------> VCC           |
      |   [GPIO 5]   -------------------------------------> TRIG          |
      |                                                                   |
      |                                      +---[1k ohm]--- ECHO         |
      |   [GPIO 18] <------------------------+                            | (HC-SR04)
      |                                      |                            |
      |                                  [2k ohm]                         |
      |                                      |                            |
      |   [GND]      <-----------------------+------------> GND           |
      |                                                                   |
      +-------------------------------------------------------------------+
      |                                                                   |
      |   [3.3V]     -------------------------------------> VCC           |
      |   [GPIO 4]   -------------------------------------> DATA          | (DHT11)
      |   [GND]      -------------------------------------> GND           |
      |                                                                   |
      +-------------------------------------------------------------------+
      |                                                                   |
      |   [GPIO 13]  -------------> [ Buzzer (+) ]                        | (Buzzer)
      |   [GND]      -------------> [ Buzzer (-) ]                        |
      |                                                                   |
      +-------------------------------------------------------------------+
      |                                                                   |
      |   [GPIO 12]  ---> [220 ohm] ---> [ LED Anode (+) ]                | (Warning
      |   [GND]      ------------------> [ LED Cathode (-) ]              |   LED)
      |                                                                   |
      +-------------------------------------------------------------------+


📌 2. HARDWARE PIN CONNECTION DETAILS

A. Ultrasonic Distance Sensor (HC-SR04)
VCC: Connects to ESP32 VIN / 5V (Provides 5V working power)
TRIG: Connects to ESP32 GPIO 5 (Sends trigger pulse)
ECHO: Connects to ESP32 GPIO 18 (Receives echo back - Requires 3.3V Step-down)
GND: Connects to ESP32 GND (Common Ground Reference)

B. Temp & Humidity Sensor (DHT11)
VCC: Connects to ESP32 3.3V (Safe operating power)
DATA: Connects to ESP32 GPIO 4 (Transmits climate metrics)
GND: Connects to ESP32 GND (Common Ground Reference)

C. Sound & Light Indicators (Buzzer & LED)
Active Buzzer (+): Connects to ESP32 GPIO 13 (Local auditory beep)
Active Buzzer (-): Connects to ESP32 GND
Red Status LED (+): Connects through a 220Ω Resistor to ESP32 GPIO 12
Red Status LED (-): Connects to ESP32 GND

⚡ 3. SAFE VOLTAGE CONVERSION FOR ECHO PIN

The HC-SR04 Echo pin outputs a 5V signal, but the ESP32 input pin only tolerates 3.3V. Connecting them directly can burn out the ESP32.

To convert 5V safely to 3.3V, we build a simple Voltage Divider Circuit:

  HC-SR04 ECHO PIN (5V Out)
           |
           v
     [ 1 kΩ Resistor ]
           |
           +----> Connect this point to ESP32 GPIO 18 (Receives ~3.3V safely)
           |
     [ 2 kΩ Resistor ]
           |
           v
      Common GND


📦 4. SENSOR ENCLOSURE & PHYSICAL LAYOUT

Sensor Top-Mounting: Always secure the HC-SR04 sensor inside the trash bin's lid facing straight down. If the sensor is pointing diagonally, soundwaves will bounce off the bin walls and log incorrect distance spikes.

DHT11 Protection: Place the DHT11 sensor near the top rim of the bin but shielded under a plastic hood to prevent water droplets or falling waste from physically scraping the delicate sensing grid.

Exterior Alert Unit: Keep the LEDs and buzzer housed in a tiny clear plastic shell outside the bin lid so sanitary staff can immediately see the light flashing even in bright sunlight.