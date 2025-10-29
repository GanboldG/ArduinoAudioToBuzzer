const int BUZZER_HIGH_PIN = 9;

void setup() {
  pinMode(BUZZER_HIGH_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  if (Serial.available() > 0) {
    String line = Serial.readStringUntil('\n');
    line.trim();

    int firstPart = line.indexOf(',');
    int secondPart = line.lastIndexOf(',');

    if (firstPart > 0 && secondPart > firstPart) {
      int freq_high  = line.substring(0, firstPart).toInt();
      int duration = line.substring(firstPart + 1).toInt();

      if (freq_high > 0) tone(BUZZER_HIGH_PIN, freq_high, duration);

      delay(duration); //delay, so the song won't speedrun
    }
  }
}