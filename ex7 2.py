import pygame
import random
import cv2
import time
from cvzone.HandTrackingModule import HandDetector
import numpy
import sys


pygame.init()
WIDTH, HEIGHT = 360, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Step Up Catch Game")

# ✅ Load after screen initialized
background_image = pygame.image.load("tempImageFt7mMj 1.png").convert_alpha()
background_image = pygame.transform.scale(background_image, (WIDTH, HEIGHT))
background_image.set_alpha(100)

# --- ฟังก์ชันตรวจจับว่ากำมือหรือไม่ ---
def is_fist(lmList):
    threshold = 70
    for tip, base in zip([8, 12, 16, 20], [6, 10, 14, 18]):
        tip_x, tip_y = lmList[tip][0], lmList[tip][1]
        base_x, base_y = lmList[base][0], lmList[base][1]
        distance = ((tip_x - base_x) ** 2 + (tip_y - base_y) ** 2) ** 0.5
        if distance > threshold:
            return False
    # เพิ่มเช็คนิ้วหัวแม่มือ (นิ้ว 4 กับ 2) ว่าห่างกันน้อยหรือเปล่า
    thumb_tip = lmList[4][0], lmList[4][1]
    index_base = lmList[2][0], lmList[2][1]
    distance_thumb_index = ((thumb_tip[0] - index_base[0]) ** 2 + (thumb_tip[1] - index_base[1]) ** 2) ** 0.5
    if distance_thumb_index > threshold:
        return False
    return True

def save_score(score):
    try:
        with open("score.txt", "a") as f:
            f.write(f"{score}\n")
    except Exception as e:
        print("Failed to save score:", e)
# --- Game Over UI ---
def draw_text(screen, text, size, x, y, color=(0, 0, 0), center=True):
    font_obj = pygame.font.SysFont("Comic Sans MS", size, bold=True)
    text_surface = font_obj.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.center = (x, y) if center else text_rect.topleft
    screen.blit(text_surface, text_rect)

def show_game_over(screen, score):
    background = pygame.image.load("tempImage.png")
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
    coin_img = pygame.image.load("coins.png")
    coin_img_small = pygame.transform.scale(coin_img, (40, 40))
    home_icon = pygame.image.load("icon.png")
    home_icon = pygame.transform.scale(home_icon, (24, 24))
    star_img = pygame.image.load("Star 1.png")
    star_img = pygame.transform.scale(star_img, (30, 30))

    while True:
        screen.blit(background, (0, 0))
        pygame.draw.rect(screen, (211, 204, 185), (15, 16, 329, 158))
        pygame.draw.rect(screen, (255, 249, 214), (24, 90, 312, 400), border_radius=20)
        pygame.draw.rect(screen, (176, 158, 114), (24, 90, 312, 400), 4, border_radius=20)
        pygame.draw.rect(screen, (232, 175, 158), (60, 70, 240, 60), border_radius=20)
        draw_text(screen, "Game Over", 28, WIDTH // 2, 100, (85, 56, 56))
        draw_text(screen, "Your Score", 24, WIDTH // 2, 150, (114, 67, 67))
        pygame.draw.rect(screen, (237, 209, 157), (119, 180, 122, 60), border_radius=20)
        draw_text(screen, str(score), 28, WIDTH // 2, 210)
        draw_text(screen, "Coins", 18, WIDTH // 2, 280, (138, 132, 97))
        pygame.draw.rect(screen, (245, 225, 109), (110, 300, 140, 28), border_radius=15)
        screen.blit(coin_img_small, (105, 295))
        draw_text(screen, "200", 20, 180, 315)
        pygame.draw.rect(screen, (252, 205, 104), (60, 350, 100, 50), border_radius=15)
        draw_text(screen, "Home", 18, 110, 375)
        pygame.draw.rect(screen, (165, 181, 129), (200, 350, 100, 50), border_radius=15)
        draw_text(screen, "Try Again", 18, 250, 375)
        pygame.draw.circle(screen, (229, 196, 175), (WIDTH // 2, 470), 40)
        screen.blit(home_icon, ((WIDTH // 2) - 12, 470 - 12))
        pygame.draw.rect(screen, (187, 218, 211), (57, 530, 246, 45), border_radius=20)
        draw_text(screen, "Double Coins x2", 20, WIDTH // 2, 550, (68, 47, 6))
        draw_text(screen, "Level: 1", 24, WIDTH // 2, 30, (104, 47, 6))
        pygame.draw.rect(screen, (0, 0, 0), (113, 620, 134, 5), border_radius=100)

        start_x = (WIDTH - (3 * 24 + 2 * 10)) // 2
        for i in range(3):
            screen.blit(star_img, (start_x + i * (24 + 10), 50))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        pygame.display.update()

# --- Game Main Code ---
pygame.init()
pygame.mixer.init()
WIDTH, HEIGHT = 360, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Step Up Catch Game')

# เพลง
try:
    pygame.mixer.music.load("-    Official Music Video (mp3cut.net).mp3")
    pygame.mixer.music.play(-1)
except Exception as e:
    print("ไม่สามารถโหลดเพลงได้:", e)

fps = 30
clock = pygame.time.Clock()

# กล้อง + Hand Detector
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)
detector = HandDetector(detectionCon=0.8, maxHands=2)

# โหลดวัตถุ
try:
    obj_img = pygame.image.load('Untitled_Artwork 3 (1).png')
    obj_img = pygame.transform.scale(obj_img, (100, 100))
except Exception as e:
    print("โหลด obj1 ไม่ได้:", e)

font1 = pygame.font.SysFont('Comic Sans MS', 24)
score = 0
finaltime = 60
start_time = time.time()
last_time = time.time()
fall_speed = 150
num_objects = 4



# วัตถุสุ่มหล่น
objects = []
for _ in range(num_objects):
    objects.append({
        'x': random.randint(0, WIDTH - 80),
        'y': random.uniform(-300, 0),
        'falling': True,
        'width': 80,
        'height': 80,
    })

running = True
while running:
    current_time = time.time()
    dt = current_time - last_time
    last_time = current_time
    time_remain = int(finaltime - (current_time - start_time))
    if time_remain <= 0:
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        show_game_over(screen, score)
        break

    ret, frame = cap.read()
    if not ret:
        print("ไม่สามารถเปิดกล้องได้")
        break
        # แสดงกล้อง
    # แสดงกล้อง
    frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frameRGB = numpy.rot90(frameRGB)
    img = pygame.surfarray.make_surface(frameRGB).convert()
    img = pygame.transform.flip(img, True, False)
    img = pygame.transform.scale(img, (WIDTH, HEIGHT))
    screen.blit(img, (0, 0))  # แสดงกล้อง

    # แสดงภาพพื้นหลังจางๆ (หลังกล้องแต่ก่อนวัตถุ)
    screen.blit(background_image, (0, 0))  # พื้นหลังแบบจาง


    # วาดวัตถุที่ตกลงมา
    for obj in objects:
        screen.blit(obj_img, (int(obj['x']), int(obj['y'])))

    frame = cv2.flip(frame, 1)
    hands, frame = detector.findHands(frame, flipType=False)

    # อัปเดตการหล่น
    for obj in objects:
        if obj['falling']:
            obj['y'] += fall_speed * dt
        if obj['y'] > HEIGHT:
            obj['x'] = random.randint(0, WIDTH - obj['width'])
            obj['y'] = random.uniform(-300, 0)
            obj['falling'] = True

    # ตรวจจับมือ และตรวจว่ากำมือหรือไม่
    if hands:
        hand1 = hands[0]
        lmList = hand1['lmList']
        if is_fist(lmList):  # 👊 ต้องกำมือถึงจะจับวัตถุได้
            hand_x, hand_y = lmList[8][0], lmList[8][1]
            scale_x = WIDTH / 640
            scale_y = HEIGHT / 480
            hand_hitbox = pygame.Rect(int(hand_x * scale_x), int(hand_y * scale_y), 40, 40)

            for obj in objects:
                obj_hitbox = pygame.Rect(int(obj['x']), int(obj['y']), obj['width'], obj['height'])
                if hand_hitbox.colliderect(obj_hitbox) and obj['falling']:
                    score += 1
                    obj['y'] = HEIGHT + 1
                    obj['falling'] = False

    # แสดงกล้อง + วัตถุ + คะแนน
    frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frameRGB = numpy.rot90(frameRGB)
    img = pygame.surfarray.make_surface(frameRGB).convert()
    img = pygame.transform.flip(img, True, False)
    img = pygame.transform.scale(img, (WIDTH, HEIGHT))
    screen.blit(img, (0, 0))  # กล้องเต็มจอ
    screen.blit(background_image, (0, 0))  # วางทับด้วยพื้นหลังโปร่งใส


    

    for obj in objects:
        screen.blit(obj_img, (int(obj['x']), int(obj['y'])))

    score_text = font1.render(f'SCORE: {score}', True, (255, 0, 255))
    screen.blit(score_text, (10, 10))
    time_text = font1.render(f'Time: {time_remain}', True, (255, 255, 255))
    screen.blit(time_text, (WIDTH - 120, 10))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.update()
    clock.tick(fps)

cap.release()
pygame.quit()