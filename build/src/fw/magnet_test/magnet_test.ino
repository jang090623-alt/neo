// 27단계 자석 극 찾기: 홀센서 A3144 오른쪽 다리(OUT) → 4번. 맞는 면을 대면 보드의 L 불이 켜짐
void setup() {
  pinMode(4, INPUT_PULLUP);
  pinMode(LED_BUILTIN, OUTPUT);
}
void loop() {
  digitalWrite(LED_BUILTIN, !digitalRead(4));
}
