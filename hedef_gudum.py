import cv2
import mediapipe as mp
import serial
import time

# Arduino seri port (Linux: "/dev/ttyUSB0", Windows: "COM6" gibi ayarlayın)
arduino = serial.Serial('COM6', 9600, timeout=1)
time.sleep(2)

# Mediapipe modülleri
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

with mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7) as hands:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Görüntüyü RGB'ye çevir
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        h, w, c = frame.shape

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                # İşaret parmağının ucu: landmark 8
                x = int(hand_landmarks.landmark[8].x * w)
                y = int(hand_landmarks.landmark[8].y * h)

                # Noktayı çiz
                cv2.circle(frame, (x, y), 10, (0, 0, 255), -1)

                # Servo için normalize et (0–180 arası açı)
                servoX = int((x / w) * 180)
                servoY = int((y / h) * 180)

                # Arduino'ya gönder
                data = f"{servoX},{servoY}\n"
                arduino.write(data.encode('utf-8'))

                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        cv2.imshow("Hand Tracking", frame)

        if cv2.waitKey(1) & 0xFF == 27:  # ESC ile çıkış
            break

cap.release()
arduino.close()
cv2.destroyAllWindows()
