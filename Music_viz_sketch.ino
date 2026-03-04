#include "Arduino_LED_Matrix.h"

ArduinoLEDMatrix matrix;

void setup() {
  // Use a fast baud rate to keep the animation fluid
  Serial.begin(115200);
  matrix.begin();
}

void loop() {
  // We expect 13 bytes: [255 header] + [12 column heights]
  if (Serial.available() >= 13) {
    if (Serial.read() == 255) { // Sync check
      uint8_t frame[8][12] = {0};
      
      for (int col = 0; col < 12; col++) {
        int height = Serial.read();
        if(height > 8) height = 8; // Safety cap
        
        // Draw the vertical bar
        for (int i = 0; i < height; i++) {
          frame[7 - i][col] = 1;
        }
      }
      matrix.renderBitmap(frame, 8, 12);
    }
  }
}