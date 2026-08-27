import pygame
import random

import gameplay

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

        return lane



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
    nitro = 0

    running = True

    # Temporary hand_x for testing
    hand_x = 450

    # Create first enemy
    enemy_x, enemy_y, enemy_lane, enemy_image = create_enemy()

    nitro_item = None

    while running:

        
        # Events

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False


        # Hand - Lane
        

        current_lane = get_lane_from_hand(hand_x)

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

        # check enemy collision
        if gameplay.check_collision(player_draw_x, mcqueen_y, 100, 140, enemy_x, enemy_y, enemy_width, enemy_height):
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

        screen.blit(
            mcqueen,
            (
                mcqueen_x - 50,
                mcqueen_y
            )
        )

        gameplay.draw_hud(screen, lives, nitro, WIDTH)


        pygame.display.update()

        clock.tick(60)


# Main


start_screen()

race_screen()

pygame.quit()
