import cv2
import pyautogui
import numpy as np
import time
import urllib.request
import os
# import face_recognition  # Vaqtincha o'chirildi

# Model faylini yuklab olish
model_path = 'hand_landmarker.task'
if not os.path.exists(model_path):
    print("📥 Model yuklab olinmoqda...")
    url = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
    urllib.request.urlretrieve(url, model_path)
    print("✅ Model yuklandi!")

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Ekran o'lchamini olish
screen_width, screen_height = pyautogui.size()

# YUZ TANISH - VAQTINCHA O'CHIRILDI (face_recognition kutubxonasi o'rnatilmagan)
# Hozircha barcha foydalanuvchilar uchun ochiq
is_authorized = True
current_user = "Foydalanuvchi"

# MediaPipe Hand Landmarker - 2 ta qo'l uchun
base_options = python.BaseOptions(model_asset_path=model_path)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=2,  # 2 ta qo'l
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# Kamerani ochish
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)
cap.set(cv2.CAP_PROP_FPS, 60)  # FPS oshirish
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Buffer kamaytirish

# O'zgaruvchilar
prev_x, prev_y = screen_width // 2, screen_height // 2
smooth_factor = 0.7
is_dragging = False
click_cooldown = 0
skip_frames = 2
window_action_cooldown = 0
last_both_hands_open = False
last_hands_distance = 0
volume_cooldown = 0

print("=" * 80)
print("       2 TA QO'L BILAN WINDOWS BOSHQARUVI - 10 BARMOQ!")
print("=" * 80)
print("\n🖐️ BIR QO'L (O'NG yoki CHAP):")
print("   👆 Ko'rsatkich - Sichqonchani harakatlantirish")
print("   👌 Bosh+Ko'rsatkich yaqin - CLICK")
print("   ✌️  Ko'rsatkich+O'rta yaqin - DRAG")
print("   ✊ Musht - Ilovani kichiklash (Win+Down)")
print("\n🙌 IKKI QO'L:")
print("   🙌 Ikkalasini ochish - Task View (Win+Tab)")
print("   ✊✊ Ikkalasini yig'ish - Desktop ko'rsatish (Win+D)")
print("   👏 Qo'llarni bir-biriga yaqinlashtirish - Volume UP")
print("   🤲 Qo'llarni uzoqlashtirish - Volume DOWN")
print("   🖐️✊ Bir ochiq, bir yig'iq - Screenshot (Win+Shift+S)")
print("   ☝️☝️ Ikkala ko'rsatkich yuqori - Oynani kattalashtirish (Win+Up)")
print("\n⌨️  Chiqish: 'Q' tugmasi")
print("=" * 80)
print("\n🎥 Kamera ishga tushmoqda...\n")

frame_count = 0
detection_result = None
# face_check_interval = 30  # Yuz tanish o'chirildi
# is_authorized = True  # Hamma uchun ochiq
# current_user = "Foydalanuvchi"

while True:
    success, frame = cap.read()
    if not success:
        print("❌ Kamera ochilmadi!")
        break
    
    frame_count += 1
    
    # Tasvirni aks ettirish
    frame = cv2.flip(frame, 1)
    frame_height, frame_width, _ = frame.shape
    
    # YUZ TANISH O'CHIRILDI - face_recognition kutubxonasi o'rnatilmagan
    # Hozircha barcha foydalanuvchilar uchun ochiq
    
    # Har kadrda emas, faqat kerakli kadrlarda aniqlash
    if frame_count % skip_frames == 0:
        # MediaPipe uchun RGB formatga o'tkazish
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Qo'lni aniqlash
        detection_result = detector.detect(mp_image)
    
    status_text = "Qo'llaringizni ko'rsating..."
    status_color = (0, 0, 255)
    
    # YUZ TANISH O'CHIRILDI - Hamma uchun ochiq
    # if not is_authorized:
    #     status_text = f"RUXSAT YO'Q! Faqat ro'yxatdan o'tganlar!"
    #     status_color = (0, 0, 255)
    
    # QO'L BOSHQARUVI
    num_hands = 0
    if detection_result and detection_result.hand_landmarks:
        num_hands = len(detection_result.hand_landmarks)
    
    # BIR QO'L - Sichqoncha boshqaruvi
    if num_hands == 1:
        hand_landmarks = detection_result.hand_landmarks[0]
        handedness = detection_result.handedness[0][0].category_name  # "Left" yoki "Right"
        
        # Barmoq uchlarini raqamlar bilan belgilash
        finger_tips = {
            1: (hand_landmarks[4], "BOSH"),      # Thumb
            2: (hand_landmarks[8], "KO'RSATKICH"),   # Index
            3: (hand_landmarks[12], "O'RTA"),    # Middle
            4: (hand_landmarks[16], "NOMSIZ"),   # Ring
            5: (hand_landmarks[20], "KICHIK")    # Pinky
        }
        
        # Barmoqlarni chizish va raqamlash
        for num, (landmark, name) in finger_tips.items():
            x_px = int(landmark.x * frame_width)
            y_px = int(landmark.y * frame_height)
            
            # Katta doira
            cv2.circle(frame, (x_px, y_px), 20, (255, 0, 0), 3)
            # Ichki doira
            cv2.circle(frame, (x_px, y_px), 8, (0, 255, 0), -1)
            # Raqam
            cv2.putText(frame, str(num), (x_px - 10, y_px + 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 3)
            # Barmoq nomi
            cv2.putText(frame, name, (x_px - 30, y_px - 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Qo'l turi
        hand_text = "O'NG QO'L" if handedness == "Right" else "CHAP QO'L"
        cv2.putText(frame, hand_text, (10, frame_height - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Barmoqlar
        thumb = hand_landmarks[4]
        thumb_x = int(thumb.x * frame_width)
        thumb_y = int(thumb.y * frame_height)
        
        index = hand_landmarks[8]
        index_x = int(index.x * frame_width)
        index_y = int(index.y * frame_height)
        
        middle = hand_landmarks[12]
        middle_x = int(middle.x * frame_width)
        middle_y = int(middle.y * frame_height)
        
        palm = hand_landmarks[0]
        palm_y = int(palm.y * frame_height)
        
        # Barmoqlar ochiqmi
        fingers_up = 0
        if thumb_y < palm_y - 20: fingers_up += 1
        if index_y < palm_y - 30: fingers_up += 1
        if middle_y < palm_y - 30: fingers_up += 1
        if hand_landmarks[16].y * frame_height < palm_y - 30: fingers_up += 1
        if hand_landmarks[20].y * frame_height < palm_y - 30: fingers_up += 1
        
        # Sichqonchani harakatlantirish
        x = int(np.interp(index.x, [0, 1], [0, screen_width]))
        y = int(np.interp(index.y, [0, 1], [0, screen_height]))
        x = int(prev_x + (x - prev_x) * smooth_factor)
        y = int(prev_y + (y - prev_y) * smooth_factor)
        pyautogui.moveTo(x, y)
        prev_x, prev_y = x, y
        
        # Masofalar
        distance_2_3 = np.sqrt((index_x - middle_x)**2 + (index_y - middle_y)**2)
        distance_1_2 = np.sqrt((thumb_x - index_x)**2 + (thumb_y - index_y)**2)
        
        current_time = time.time()
        
        # MUSHT - Kichiklash
        if fingers_up == 0 and current_time - window_action_cooldown > 1.0:
            pyautogui.hotkey('win', 'down')
            status_text = "KICHIKLANDI! ✊"
            status_color = (255, 0, 0)
            window_action_cooldown = current_time
        
        # DRAG
        elif distance_2_3 < 40:
            if not is_dragging and current_time - click_cooldown > 0.3:
                pyautogui.mouseDown()
                is_dragging = True
                click_cooldown = current_time
            status_text = "DRAG (2+3)"
            status_color = (0, 255, 255)
            cv2.line(frame, (index_x, index_y), (middle_x, middle_y), (0, 255, 255), 5)
        
        # CLICK
        elif distance_1_2 < 40:
            if is_dragging:
                pyautogui.mouseUp()
                is_dragging = False
            if current_time - click_cooldown > 0.5:
                pyautogui.click()
                click_cooldown = current_time
                status_text = "CLICK! (1+2)"
                status_color = (255, 0, 255)
            cv2.line(frame, (thumb_x, thumb_y), (index_x, index_y), (255, 0, 255), 5)
        
        else:
            if is_dragging:
                pyautogui.mouseUp()
                is_dragging = False
            status_text = f"1 QO'L - {fingers_up}/5 barmoq"
            status_color = (0, 255, 0)
    
    # IKKI QO'L - Maxsus funksiyalar
    elif num_hands == 2:
        hand1 = detection_result.hand_landmarks[0]
        hand2 = detection_result.hand_landmarks[1]
        
        handedness1 = detection_result.handedness[0][0].category_name
        handedness2 = detection_result.handedness[1][0].category_name
        
        # Har ikkala qo'lning barmoqlarini raqamlash
        for hand_idx, (hand, handedness) in enumerate([(hand1, handedness1), (hand2, handedness2)]):
            color = (255, 100, 0) if handedness == "Right" else (0, 100, 255)
            
            finger_tips = {
                1: (hand[4], "BOSH"),
                2: (hand[8], "KO'RSATKICH"),
                3: (hand[12], "O'RTA"),
                4: (hand[16], "NOMSIZ"),
                5: (hand[20], "KICHIK")
            }
            
            for num, (landmark, name) in finger_tips.items():
                x_px = int(landmark.x * frame_width)
                y_px = int(landmark.y * frame_height)
                
                # Doira
                cv2.circle(frame, (x_px, y_px), 18, color, 3)
                cv2.circle(frame, (x_px, y_px), 7, (0, 255, 0), -1)
                # Raqam
                cv2.putText(frame, str(num), (x_px - 8, y_px + 8), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Qo'l turlari
        hand1_text = "O'NG" if handedness1 == "Right" else "CHAP"
        hand2_text = "O'NG" if handedness2 == "Right" else "CHAP"
        cv2.putText(frame, f"{hand1_text} + {hand2_text} QO'L", (10, frame_height - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        # Har ikkala qo'lning markazini topish
        palm1 = hand1[0]
        palm1_x = int(palm1.x * frame_width)
        palm1_y = int(palm1.y * frame_height)
        
        palm2 = hand2[0]
        palm2_x = int(palm2.x * frame_width)
        palm2_y = int(palm2.y * frame_height)
        
        # Qo'llar orasidagi masofa
        hands_distance = np.sqrt((palm1_x - palm2_x)**2 + (palm1_y - palm2_y)**2)
        
        # Har qo'lning barmoqlari
        def count_fingers(hand):
            palm_y = int(hand[0].y * frame_height)
            fingers = 0
            if int(hand[4].y * frame_height) < palm_y - 20: fingers += 1
            if int(hand[8].y * frame_height) < palm_y - 30: fingers += 1
            if int(hand[12].y * frame_height) < palm_y - 30: fingers += 1
            if int(hand[16].y * frame_height) < palm_y - 30: fingers += 1
            if int(hand[20].y * frame_height) < palm_y - 30: fingers += 1
            return fingers
        
        fingers1 = count_fingers(hand1)
        fingers2 = count_fingers(hand2)
        total_fingers = fingers1 + fingers2
        
        # Ko'rsatkich barmoqlar yuqorida
        index1_y = int(hand1[8].y * frame_height)
        index2_y = int(hand2[8].y * frame_height)
        both_index_up = (index1_y < palm1_y - 30) and (index2_y < palm2_y - 30)
        
        current_time = time.time()
        
        # Qo'llar orasiga chiziq
        cv2.line(frame, (palm1_x, palm1_y), (palm2_x, palm2_y), (255, 255, 0), 3)
        cv2.circle(frame, (palm1_x, palm1_y), 15, (0, 255, 255), -1)
        cv2.circle(frame, (palm2_x, palm2_y), 15, (0, 255, 255), -1)
        
        # Masofa ko'rsatish
        cv2.putText(frame, f"Masofa: {int(hands_distance)}px", 
                   ((palm1_x + palm2_x) // 2, (palm1_y + palm2_y) // 2 - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # IKKI QO'L OCHIQ - Task View
        if total_fingers >= 8 and not last_both_hands_open and current_time - window_action_cooldown > 1.5:
            pyautogui.hotkey('win', 'tab')
            status_text = "TASK VIEW! 🙌"
            status_color = (0, 255, 255)
            window_action_cooldown = current_time
            last_both_hands_open = True
        
        # IKKI QO'L YIG'IQ - Desktop
        elif total_fingers <= 2 and last_both_hands_open and current_time - window_action_cooldown > 1.5:
            pyautogui.hotkey('win', 'd')
            status_text = "DESKTOP! ✊✊"
            status_color = (255, 100, 0)
            window_action_cooldown = current_time
            last_both_hands_open = False
        
        # IKKALA KO'RSATKICH YUQORI - Kattalashtirish
        elif both_index_up and current_time - window_action_cooldown > 1.5:
            pyautogui.hotkey('win', 'up')
            status_text = "KATTALASHTIRISH! ☝️☝️"
            status_color = (0, 255, 0)
            window_action_cooldown = current_time
        
        # QO'LLARNI YAQINLASHTIRISH - Volume UP
        elif hands_distance < 150 and last_hands_distance > 200 and current_time - volume_cooldown > 0.3:
            pyautogui.press('volumeup')
            status_text = "OVOZ OSHDI! 👏"
            status_color = (255, 255, 0)
            volume_cooldown = current_time
        
        # QO'LLARNI UZOQLASHTIRISH - Volume DOWN
        elif hands_distance > 400 and last_hands_distance < 350 and current_time - volume_cooldown > 0.3:
            pyautogui.press('volumedown')
            status_text = "OVOZ KAMAYDI! 🤲"
            status_color = (255, 150, 0)
            volume_cooldown = current_time
        
        # BIR OCHIQ BIR YIG'IQ - Screenshot
        elif (fingers1 >= 4 and fingers2 <= 1) or (fingers2 >= 4 and fingers1 <= 1):
            if current_time - window_action_cooldown > 1.5:
                pyautogui.hotkey('win', 'shift', 's')
                status_text = "SCREENSHOT! 🖐️✊"
                status_color = (255, 0, 255)
                window_action_cooldown = current_time
        
        else:
            status_text = f"2 QO'L - {total_fingers}/10 barmoq | Masofa: {int(hands_distance)}px"
            status_color = (0, 255, 0)
        
        last_hands_distance = hands_distance
        
        if total_fingers >= 8:
            last_both_hands_open = True
        elif total_fingers <= 2:
            last_both_hands_open = False
    
    # Status paneli
    cv2.rectangle(frame, (0, 0), (frame_width, 80), (50, 50, 50), -1)
    
    cv2.putText(frame, status_text, (10, 35), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
    
    cv2.putText(frame, f"QO'LLAR: {num_hands}  |  Ekran: {prev_x}, {prev_y}", (10, 65),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Oynani ko'rsatish
    cv2.imshow('Qol Harakatlari - Chiqish: Q', frame)
    
    # Chiqish
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Tozalash
if is_dragging:
    pyautogui.mouseUp()
cap.release()
cv2.destroyAllWindows()
print("\n✅ Dastur to'xtatildi. Xayr!")
