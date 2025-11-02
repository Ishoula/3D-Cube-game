#include <SoftwareSerial.h>

// Bluetooth HC-05 pins
#define BT_RX 11   // Arduino RX (connect to HC-05 TX)
#define BT_TX 10   // Arduino TX (connect to HC-05 RX)
SoftwareSerial BT(BT_RX, BT_TX);

// Joystick pins
#define JOY_X A0
#define JOY_Y A1
#define JOY_BTN 2   // Joystick push button

int xVal, yVal, btnVal;

// Deadzone to avoid drifting
int deadzone = 200;  

void setup() {
  Serial.begin(9600);
  BT.begin(9600);

  pinMode(JOY_BTN, INPUT_PULLUP);

  Serial.println("✅ Joystick Bluetooth Controller Ready");
}

void loop() {
  // Read joystick values
  xVal = analogRead(JOY_X);
  yVal = analogRead(JOY_Y);
  btnVal = digitalRead(JOY_BTN);

  String cmd = "0"; // Default (no movement)

  // ----- DETECT DIRECTION ------
  
  // Up (W)
  if (yVal > 512 + deadzone) {
    cmd = "W";
  }
  // Down (S)
  else if (yVal < 512 - deadzone) {
    cmd = "S";
  }

  // Right (D)
  if (xVal > 512 + deadzone) {
    cmd = "D";
  }
  // Left (A)
  else if (xVal < 512 - deadzone) {
    cmd = "A";
  }

  // Button pressed (Jump)
  if (btnVal == LOW) {
    cmd = "J";
  }

  // Send command
  BT.println(cmd);
  Serial.println(cmd); // Debug monitor

  delay(60); // Avoid flooding
}
