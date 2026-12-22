// 3D프린팅 수동변속기 → PC 게임 컨트롤러 + 모터 보호 + 엔진 흉내 (아두이노 레오나르도)  v5
// GAME 0 = 게임 없이 변속기만 (라이브러리 필요 없음). 1 = PC 게임 컨트롤러로도 씀 ("Joystick" by Matthew Heironimus 라이브러리 설치)
#define GAME 0
//
// v5 (2026-12) 엔진 흉내
//  - 가속 페달은 아두이노만 읽고(A0), 키트 컨트롤러에는 아두이노가 만든 가속 신호를 보냄 (D3 PWM → 저항·축전기 → 컨트롤러 신호선)
//  - 시동: 안전 회로 닫힘 + 가속 페달 뗌 + 클러치 끝까지 밟음을 1초 → 릴레이 켬, 0.5초 뒤 아이들링
//  - 아이들링: 페달을 떼도 IDLE 만큼 돎. 페달 = 아이들 ~ 최대
//  - 회전 올라가는 속도: 중립·클러치 밟음 = 빠름, 기어 물림 = 높은 단일수록 느림. 내려갈 때도 서서히
//  - 시동 꺼짐(엔진 스톨 흉내 + 막힘 보호): 기어 물림 + 클러치 뗌인데 출력축 펄스가 5초 없으면 → 릴레이 끔. 다시 시동 절차
//  - 차 속도(Rx): 아두이노가 계산 (차 무게 흉내). 기어 물림이면 페달 쪽으로 천천히 변하고 모터가 그 속도에 맞춰 돎 → 실제 출력축 = 차 속도
//    클러치 밟음·중립이면 굴러가며 서서히 줄어듦. 다시 물리면 모터가 차 속도에 맞춰 올라가거나 내려감 (변속 후 속도 유지)
//  - 안전: 비상정지·덮개는 아두이노와 상관없이 릴레이 코일을 끊음. 열리면 시동 꺼짐. 아두이노가 리셋돼도 가속 신호는 풀다운 저항으로 0
//  - IDLE·RISE·FALL·BRAKE·COAST·FULL_RPM 은 초기값 → 실제 모터로 맞추기
// 게임과의 약속(축·버튼)
//   축0(X)=핸들 축1(Y)=가속 축2(Z)=클러치 축3(Rx)=게임 속 차 속도(출력축 rpm 단위 0~2000) 축4(Ry)=브레이크
//   버튼0~4=1~5단 버튼5=후진 (아무 버튼도 안 눌림=중립) 버튼6=코스 복귀

#if GAME
#include <Joystick.h>
#endif

// ---------- 핀 ----------
const byte GEAR_PIN[6] = {4, 5, 6, 8, 9, 10};  // 1단, 2단, 3단, 4단, 5단, 후진 (A3144: 자석 가까이 → LOW)
const byte RESET_PIN   = 11;                   // 코스 복귀 버튼 (누르면 LOW)
const byte RPM_PIN     = 7;                    // 출력축 홀 센서 (인터럽트 핀)
const byte RELAY_PIN   = 12;                   // 5V 릴레이 모듈 IN (모터 전원)
const byte THR_PIN     = 3;                    // v5: 컨트롤러 가속 신호 (PWM → 4.7k → 신호점, 신호점 → 10uF → GND, 신호점 → 10k x3 → GND)
const byte SAFETY_PIN  = A4;                   // 안전 회로 감지 (12V → 10k → 핀 → 4.7k → GND)
const byte PEDAL_PIN   = A0;                   // 가속 페달 신호 (페달 전원은 아두이노 5V·GND)
const byte CLUTCH_PIN  = A1;                   // 클러치 페달 가변저항
const byte STEER_PIN   = A2;                   // 핸들 가변저항
const byte BRAKE_PIN   = A3;                   // 브레이크 페달 가변저항

// ---------- 보정값 (시리얼 모니터 115200 의 raw 값을 보고 바꾸세요) ----------
int PEDAL_MIN = 0,   PEDAL_MAX = 1023;         // 가속 페달 뗌 / 끝까지 (raw). 컨트롤러에 보내는 전압도 이 범위
int CLUTCH_MIN = 0,  CLUTCH_MAX = 1023;        // 클러치 뗐을 때 = MIN, 끝까지 밟았을 때 = MAX
int STEER_MIN = 0,   STEER_MAX = 1023;
int BRAKE_MIN = 0,   BRAKE_MAX = 1023;
const byte MAGNETS_PER_TURN = 4;               // 표시 바퀴 자석 4개
const int  RPM_MAX = 2000;
const bool RELAY_ACTIVE_LOW = true;            // 흔한 릴레이 모듈은 IN=LOW 일 때 켜짐. 반대면 false
const float OUT_K = 30.0 / 34.7;               // 신호점 전압 / D3 전압 (4.7k 와 30k 분압)
const bool ENGINE_SIM = true;                  // true = 엔진 흉내 (페달 → 아두이노 → D3 → 컨트롤러, 축전기 필요)
                                               // false = 원래 배선 (페달 → 컨트롤러 그대로 + 페달 신호선을 A0 에도). 아이들링 없음, D3 안 씀
const int  PEDAL_PUSH = 307;                   // ENGINE_SIM=false 일 때: 30% 이상 밟았는데 출력축이 5초 멈춰 있으면 시동 꺼짐

// ---------- 엔진·차 흉내 (초기값: 실제 모터로 맞추기) ----------
const float IDLE = 0.15;                       // 아이들링 = 페달 범위의 15%
const float RISE_FREE_S = 0.4;                 // 중립·클러치 밟음: 아이들 → 최대 걸리는 시간 (초)
const float RISE_GEAR_S[6] = {1.0, 1.4, 1.8, 2.2, 2.6, 1.4};   // 기어 물림 1~5단·R
const float FALL_S = 0.8;                      // 최대 → 아이들 (초)
const float BRAKE_S = 2.0;                     // 기어 물림에서 페달을 뗐을 때 최대 → 아이들 속도 (엔진 브레이크, 초)
const float COAST_S = 8.0;                     // 클러치 밟음·중립일 때 차 속도가 약 1/3 로 줄어드는 시간 (초)
const float FULL_RPM[6] = {58, 83, 115, 148, 200, 69};   // 가속 최대일 때 출력축 rpm (12V 무부하 1500rpm 가정 이론값, 계산서 → 실측으로 바꾸기)
const float SNAP_S = 0.3;                      // 클러치가 물릴 때 모터가 차 속도에 맞춰 가는 시간 (갑자기 튀지 않게)

// ---------- 판단 기준 (0~1023 으로 편 값) ----------
const int  PEDAL_IDLE = 51;                    // 5% 미만 = 페달 뗌
const int  CLUTCH_FREE = 153;                  // 15% 미만 = 클러치 뗌(물림)
const int  CLUTCH_DOWN = 870;                  // 85% 이상 = 클러치 끝까지 (시동)
const unsigned long JAM_MS = 5000, START_MS = 1000, SPINUP_MS = 500;   // 막힘 5초 = 와셔 +3.5K (계산서 3-2)

#if GAME
Joystick_ Joystick(JOYSTICK_DEFAULT_REPORT_ID, JOYSTICK_TYPE_JOYSTICK,
                   7, 0, true, true, true, true, true, false, false, false, false, false);
#endif

volatile unsigned long lastPulseUs = 0, periodUs = 0, lastPulseMs = 0;
void onPulse() {
  unsigned long t = micros();
  if (t - lastPulseUs > 3000) { periodUs = t - lastPulseUs; lastPulseUs = t; lastPulseMs = millis(); }   // 3ms 미만 잡음 무시
}

int scaled(int raw, int lo, int hi) { return constrain(map(raw, lo, hi, 0, 1023), 0, 1023); }

void setRelay(bool on) { digitalWrite(RELAY_PIN, (on ^ RELAY_ACTIVE_LOW) ? HIGH : LOW); }

// 차 속도 → 엔진: 기어가 물리면 모터는 차 속도에 맞춰 돎 (실제 차처럼 바퀴가 엔진을 돌림)
// 가속 신호: c = 0(페달 뗀 전압) ~ 1(끝까지 밟은 전압). 컨트롤러가 받는 전압이 페달 그대로가 되게 분압을 되돌림
int thrPwm(float c) {
  float raw = PEDAL_MIN + constrain(c, 0.0, 1.0) * (PEDAL_MAX - PEDAL_MIN);
  return constrain((int)(raw * 255.0 / 1023.0 / OUT_K + 0.5), 0, 255);
}

void setup() {
  analogWrite(THR_PIN, 0);                                  // 가속 0 을 먼저
  setRelay(false); pinMode(RELAY_PIN, OUTPUT);             // 출력으로 바꾸기 전에 차단 값을 먼저 써서 켜지는 순간의 짧은 ON 을 막음
  for (byte i = 0; i < 6; i++) pinMode(GEAR_PIN[i], INPUT_PULLUP);
  pinMode(RPM_PIN, INPUT_PULLUP);
  pinMode(RESET_PIN, INPUT_PULLUP);
  pinMode(SAFETY_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(RPM_PIN), onPulse, FALLING);
#if GAME
  Joystick.setXAxisRange(0, 1023); Joystick.setYAxisRange(0, 1023); Joystick.setZAxisRange(0, 1023);
  Joystick.setRxAxisRange(0, RPM_MAX); Joystick.setRyAxisRange(0, 1023);
  Joystick.begin();
#endif
  Serial.begin(115200);
}

enum State { OFF, RUN, STALL };
State st = OFF;
unsigned long startSince = 0, runSince = 0, engagedSince = 0, lastPrint = 0, lastLoop = 0;
bool startReady = false;                       // 시동은 클러치를 뗐다가 다시 끝까지 밟아야 (꺼진 뒤 밟고 있던 채로 저절로 걸리지 않게)
float eng = 0.0, car = 0.0;                    // eng: 가속 신호 0~1, car: 게임 차 속도 (출력축 rpm 단위)

void loop() {
  unsigned long now = millis();
  float dt = lastLoop ? (now - lastLoop) / 1000.0 : 0.0;
  lastLoop = now;
  // 1) 기어
  byte on = 0, gear = 0;
  for (byte i = 0; i < 6; i++) if (digitalRead(GEAR_PIN[i]) == LOW) { on++; gear = i + 1; }
  // 2) 아날로그
  int pedalRaw = analogRead(PEDAL_PIN), clutchRaw = analogRead(CLUTCH_PIN);
  int pedal = scaled(pedalRaw, PEDAL_MIN, PEDAL_MAX), clutch = scaled(clutchRaw, CLUTCH_MIN, CLUTCH_MAX);
#if GAME
  int steerRaw = analogRead(STEER_PIN), brakeRaw = analogRead(BRAKE_PIN);
  for (byte i = 0; i < 6; i++) Joystick.setButton(i, on == 1 && gear == i + 1);
  Joystick.setButton(6, digitalRead(RESET_PIN) == LOW);
  Joystick.setXAxis(scaled(steerRaw, STEER_MIN, STEER_MAX));
  Joystick.setYAxis(pedal);
  Joystick.setZAxis(clutch);
  Joystick.setRyAxis(scaled(brakeRaw, BRAKE_MIN, BRAKE_MAX));
#endif
  // 3) 출력축 rpm: 마지막 펄스 간격, 2초 동안 펄스가 없으면 0
  noInterrupts(); unsigned long last = lastPulseUs, per = periodUs, lastMs = lastPulseMs; interrupts();
  int rpm = 0;
  if (per > 0 && micros() - last < 2000000UL) rpm = (long)(60000000UL / per) / MAGNETS_PER_TURN;
  bool inGear = (on == 1);
  bool engaged = inGear && clutch < CLUTCH_FREE;           // 동력이 바퀴까지 감
  // 4) 시동·시동 꺼짐
  bool safetyOk = digitalRead(SAFETY_PIN) == HIGH;
  if (!safetyOk) { if (st == RUN) st = OFF; startReady = false; }   // 비상정지·덮개 열림: 클러치를 뗐다 다시 밟아야 시동
  else if (clutch < CLUTCH_DOWN) startReady = true;
  bool startCond = safetyOk && startReady && pedal < PEDAL_IDLE && clutch >= CLUTCH_DOWN;
  if (st != RUN) {
    if (startCond) { if (startSince == 0) startSince = now; } else startSince = 0;
    if (startSince && now - startSince >= START_MS) { st = RUN; runSince = now; eng = 0.0; startSince = 0; }
  }
  // 시동 꺼짐: 동력이 바퀴까지 가는데(기어 + 클러치 뗌) 출력축 펄스가 JAM_MS 동안 없음 (물린 순간부터 셈)
  if (engaged) { if (engagedSince == 0) engagedSince = now; } else engagedSince = 0;
  long quiet = (long)(millis() - lastMs);                  // 펄스 시각을 읽은 뒤의 시각으로 (끼어든 펄스 때 음수 방지)
  bool pushing = ENGINE_SIM || pedal > PEDAL_PUSH;         // 원래 배선: 페달을 떼면 모터가 서는 게 정상이라 밟고 있을 때만 막힘으로 봄
  if (!pushing) engagedSince = now;
  if (st == RUN && engaged && pushing && now - engagedSince >= JAM_MS && quiet >= (long)JAM_MS) { st = STALL; startReady = false; }
  // 5) 엔진·차 흉내
  float want = 0.0;                                         // 페달이 원하는 엔진 (0~1)
  if (st == RUN && now - runSince >= SPINUP_MS) want = IDLE + (1.0 - IDLE) * pedal / 1023.0;
  if (!ENGINE_SIM) {
    // 원래 배선: 모터는 페달이 직접 돌림. 차 속도는 물려 있으면 실제 출력축을 차 무게만큼 천천히 따라가고, 아니면 굴러감
    if (engaged && st == RUN) {
      float full = FULL_RPM[gear - 1];
      float up = full * (1.0 - IDLE) / RISE_GEAR_S[gear - 1], dn = full * (1.0 - IDLE) / BRAKE_S;
      car += constrain(rpm - car, -dn * dt, up * dt);
    } else car -= car * min(1.0, dt / COAST_S);
    eng = 0.0;
  } else if (engaged && st == RUN) {
    // 기어 물림: 차 속도가 페달이 원하는 속도로 천천히 감 (차 무게), 모터는 그 차 속도에 맞춰 돎
    float full = FULL_RPM[gear - 1];
    float vt = want * full;
    float up = full * (1.0 - IDLE) / RISE_GEAR_S[gear - 1], dn = full * (1.0 - IDLE) / BRAKE_S;
    car += constrain(vt - car, -dn * dt, up * dt);
    float need = constrain(car / full, 0.0, 1.0);
    eng += constrain(need - eng, -dt / SNAP_S, dt / SNAP_S);
  } else {
    // 중립·클러치 밟음: 엔진은 페달대로 빨리 오르내리고, 차는 굴러가며 서서히 느려짐
    if (want > eng) eng = min(want, eng + dt * (1.0 - IDLE) / RISE_FREE_S);
    else            eng = max(want, eng - dt * (1.0 - IDLE) / FALL_S);
    car -= car * min(1.0, dt / COAST_S);
  }
  if (st != RUN) eng = 0.0;
  setRelay(st == RUN);
  analogWrite(THR_PIN, (ENGINE_SIM && st == RUN) ? thrPwm(eng) : 0);   // 시동 꺼짐·원래 배선: 0V
  // 6) 게임 속 차 속도 (출력축 rpm 단위): 물려 있으면 실제 출력축도 이 속도로 돎
#if GAME
  Joystick.setRxAxis(constrain((int)car, 0, RPM_MAX));
#endif
  // 7) 보정·상태 출력
  if (now - lastPrint >= 200) {
    lastPrint = now;
    Serial.print("pedal="); Serial.print(pedalRaw);
    Serial.print(" clutch="); Serial.print(clutchRaw);
#if GAME
    Serial.print(" steer="); Serial.print(steerRaw);
    Serial.print(" brake="); Serial.print(brakeRaw);
#endif
    Serial.print(" gear="); Serial.print(on == 1 ? gear : 0);          // 1~5단, 6 = 후진, 0 = 중립
    Serial.print(" gearSensors="); Serial.print(on);
    Serial.print(" rpm="); Serial.print(rpm);
    Serial.print(" car="); Serial.print((int)car);
    Serial.print(" thr="); Serial.print((int)(eng * 100)); Serial.print("%");
    Serial.print(" safety="); Serial.print(safetyOk ? "OK" : "OPEN");
    Serial.print(" engine="); Serial.println(st == RUN ? "RUN" : (st == STALL ? "STALL(클러치 끝까지+페달 뗌 1초 = 다시 시동)" : "OFF(클러치 끝까지+페달 뗌 1초 = 시동)"));
  }
  delay(5);
}
