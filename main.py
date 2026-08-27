import pygame
import random
import threading
import time

from ultralytics import YOLO
import cv2

import gameplay


model = YOLO(
    r"YOLO-model/model_v2.pt"
)

 # function to get the actual_x
def get_actual_x (x1,x2,frame) :
    x_center = (x1 + x2)/2
    actual_x = x_center/frame.shape[1]  
    return actual_x


cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

tracking_lock = threading.Lock()
latest_actual_x = 0.5
latest_boost = False

def update_camera_tracking():
    global latest_actual_x, latest_boost
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            continue
        frame = cv2.flip(frame, 1)

        results = model.track(frame, persist=True, tracker="bytetrack.yaml", imgsz=320, verbose=False)
        
        local_actual_x = None
        local_boost = False
        
        if results and len(results) > 0:
            box = results[0].boxes
            for i in range(len(box)):
                cls = int(box.cls[i])
                x1, y1, x2, y2 = box.xyxy[i]

                if cls == 0:
                    local_actual_x = get_actual_x(x1, x2, frame)
                elif cls == 1:
                    local_actual_x = get_actual_x(x1, x2, frame)
                    local_boost = True
                else:
                    print("not detected")

            annotated_frame = results[0].plot()   # to view the bounding box and the tracking id in the frame
            cv2.imshow("webcam control", annotated_frame)
            cv2.waitKey(1)

        with tracking_lock:
            if local_actual_x is not None:
                latest_actual_x = local_actual_x
            latest_boost = local_boost

        time.sleep(0.001)

tracking_thread = threading.Thread(target=update_camera_tracking, daemon=True)
tracking_thread.start()


# Initiate Pygame

pygame.init()

WIDTH = 900
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("McQueen Race")

clock = pygame.time.Clock()



# Load Images

background = pygame.image.load("imgs/road.png")
mcqueen = pygame.image.load("imgs/mcqueen.png")
enemy1 = pygame.image.load("imgs/enemy1.png")
enemy2 = pygame.image.load("imgs/enemy2.png")
enemy3 = pygame.image.load("imgs/enemy3.png")
enemy4 = pygame.image.load("imgs/enemy4.png")


background = pygame.transform.scale(
    background,
    (WIDTH, HEIGHT)
)

mcqueen = pygame.transform.scale(
    mcqueen,
    (100, 140)
)

# Function to invert an image's colors
def invert_image(image):
    """Inverts the colors of a Pygame surface while preserving transparency."""
    inverted_image = image.copy()
    
    # Lock the surface for pixel access
    pixels = pygame.PixelArray(inverted_image)
    
    # Iterate through each pixel and invert the color
    for x in range(inverted_image.get_width()):
        for y in range(inverted_image.get_height()):
            # Get the pixel color, keeping alpha separate
            rgb = inverted_image.unmap_rgb(pixels[x][y])
            if rgb.a > 0: # Only invert non-transparent pixels
                inverted_color = pygame.Color(255 - rgb.r, 255 - rgb.g, 255 - rgb.b, rgb.a)
                pixels[x][y] = inverted_image.map_rgb(inverted_color)

    # Unlock the surface
    del pixels
    return inverted_image

# Pre-render the inverted McQueen for performance
mcqueen_inverted = invert_image(mcqueen)

enemies = [
    pygame.transform.scale(enemy1, (80, 120)),
    pygame.transform.scale(enemy2, (80, 120)),
    pygame.transform.scale(enemy3, (80, 120)),
    pygame.transform.scale(enemy4, (80, 120))
]


# Road and Lanes

road_left = 180
road_right = 720

lane_width = (road_right - road_left) / 3

lane_centers = [
    road_left + lane_width / 2,
    road_left + lane_width + lane_width / 2,
    road_left + 2 * lane_width + lane_width / 2
]


# Hand X -Lane

def get_lane_from_hand(hand_x):

    if hand_x < road_left:
        return 0

    elif hand_x >= road_right:
        return 2

    else:
        lane = int(
            (hand_x - road_left) / lane_width
        )

        return min(2, max(0, lane))



# McQueen


current_lane = 1

mcqueen_x = lane_centers[current_lane]
mcqueen_y = 530



# Enemy Settings

enemy_width = 80
enemy_height = 120

enemy_speed = 5

MIN_SPAWN_DISTANCE = 250


# Create Safe Enemy

def create_enemy():

    while True:

        # Choose random lane
        enemy_lane = random.randrange(3)

        # Start above the screen
        enemy_y = -enemy_height

        # Check vertical distance from McQueen
        distance = abs(enemy_y - mcqueen_y)

        if distance >= MIN_SPAWN_DISTANCE:
            break

    enemy_x = lane_centers[enemy_lane] - enemy_width / 2
    enemy_image = random.choice(enemies)

    return enemy_x, enemy_y, enemy_lane, enemy_image


# Start Screen

def start_screen():

    start = True

    title_font = pygame.font.Font(None, 80)
    button_font = pygame.font.Font(None, 40)

    button_rect = pygame.Rect(
        325,
        450,
        250,
        80
    )

    while start:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if button_rect.collidepoint(event.pos):
                    start = False

        screen.blit(
            background,
            (0, 0)
        )

        title = title_font.render(
            "McQueen Race",
            True,
            (255, 255, 255)
        )

        title_rect = title.get_rect(
            center=(WIDTH // 2, 150)
        )

        screen.blit(
            title,
            title_rect
        )

        pygame.draw.rect(
            screen,
            (0, 200, 0),
            button_rect
        )

        button_text = button_font.render(
            "START RACE",
            True,
            (255, 255, 255)
        )

        button_text_rect = button_text.get_rect(
            center=button_rect.center
        )

        screen.blit(
            button_text,
            button_text_rect
        )

        pygame.display.update()

        clock.tick(60)


# Race Screen

def race_screen():

    global current_lane
    global mcqueen_x
    global enemy_speed

    lives = 3
    nitro = 1

    running = True

    # Temporary hand_x for testing
    hand_x = 420

    # Create first enemy
    enemy_x, enemy_y, enemy_lane, enemy_image = create_enemy()

    nitro_item = None
    last_nitro_time = 0
    nitro_cooldown = 2.0
    nitro_invincibility_duration = 1.5 # Duration of invincibility after nitro use
    is_invincible = False
    invincibility_timer = 0

    while running:

        dt = clock.tick(60) / 1000.0 # Delta time in seconds for smoother timers

        # camera

        with tracking_lock:
            actual_x = latest_actual_x
            boost = latest_boost

        print((actual_x*540)+180)
            
        # --------------

        
        # Events

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False


        # Hand - Lane
        

        current_lane = get_lane_from_hand((actual_x*540)+180)

        mcqueen_x = lane_centers[current_lane]

        player_draw_x = mcqueen_x - 50

        # Move Enemy

        enemy_y += enemy_speed

        # Bonus - Increase speed over time
        enemy_speed += 0.001

        # attempt to spawn nitro if none are on screen
        if nitro_item is None:
            nitro_item = gameplay.create_nitro_item(lane_centers)
        # nitro collision
        if nitro_item:
            nitro_item["y"] += enemy_speed

            # pickup collision (max nitro at 3)
            if gameplay.check_collision(player_draw_x, mcqueen_y, 100, 140, 
                                       nitro_item["x"], nitro_item["y"], 50, 50):
                nitro = min(3, nitro + 1)
                nitro_item = None
            
            # remove if it falls past the bottom
            elif nitro_item["y"] > HEIGHT:
                nitro_item = None

        current_time = time.time()
        # Use nitro on boost gesture, if available and off cooldown
        if boost and nitro >= 1 and (current_time - last_nitro_time >= nitro_cooldown):
            nitro -= 1
            last_nitro_time = current_time
            is_invincible = True
            invincibility_timer = nitro_invincibility_duration

        # Handle invincibility timer
        if is_invincible:
            invincibility_timer -= dt
            if invincibility_timer <= 0:
                is_invincible = False
                invincibility_timer = 0

        # check enemy collision
        if gameplay.check_collision(player_draw_x, mcqueen_y, 100, 140, enemy_x, enemy_y, enemy_width, enemy_height):
            # Only decrease lives if not invincible
            if not is_invincible:
                lives -= 1
                # respawn Enemy
                enemy_x, enemy_y, enemy_lane, enemy_image = create_enemy()
                
                if lives <= 0:
                    running = False  # end


        # Respawn Enemy
        

        if enemy_y > HEIGHT:

            enemy_x, enemy_y, enemy_lane, enemy_image = create_enemy()


        # Draw Background

        screen.blit(
            background,
            (0, 0)
        )


        
        # Draw Lane Lines
        

        pygame.draw.line(
            screen,
            (255, 255, 255),
            (360, 0),
            (360, HEIGHT),
            4
        )

        pygame.draw.line(
            screen,
            (255, 255, 255),
            (540, 0),
            (540, HEIGHT),
            4
        )

        gameplay.draw_nitro_item(screen, nitro_item)

        # Draw Enemy

        screen.blit(
            enemy_image,
            (
                enemy_x,
                enemy_y
            )
        )


        
        # Draw McQueen

        # Draw inverted car if invincible, otherwise normal car
        car_image = mcqueen_inverted if is_invincible else mcqueen
        screen.blit(
            car_image,
            (
                mcqueen_x - 50,
                mcqueen_y
            )
        )

        gameplay.draw_hud(screen, lives, nitro, WIDTH)


        pygame.display.update()


# Main


start_screen()

race_screen()

pygame.quit()
cap.release()
cv2.destroyAllWindows()