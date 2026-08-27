import pygame
import random


ICON_SIZE = (35, 35)
MARGIN_RIGHT = 20
MARGIN_TOP = 20
SPACING = 10

NITRO_ITEM_SIZE = (80, 80)
NITRO_SPAWN_CHANCE = 0.005


heart_img = None
nitro_img = None
nitro_pickup_img = None

def init_assets():
    # loads and scales images
    global heart_img, nitro_img, nitro_pickup_img
    
    
    raw_heart = pygame.image.load("imgs/live.png").convert_alpha()
    raw_nitro = pygame.image.load("imgs/nitro.png").convert_alpha()
    
    heart_img = pygame.transform.scale(raw_heart, ICON_SIZE)
    nitro_img = pygame.transform.scale(raw_nitro, ICON_SIZE)
    nitro_pickup_img = pygame.transform.scale(raw_nitro, NITRO_ITEM_SIZE)


def draw_hud(screen, lives, nitro, screen_width):
    # to load it initiate only if its not loaded
    if heart_img is None or nitro_img is None:
        init_assets()

    # Draw Lives
    for i in range(lives):
        x = screen_width - MARGIN_RIGHT - (i + 1) * ICON_SIZE[0] - (i * SPACING)
        y = MARGIN_TOP
        screen.blit(heart_img, (x, y))

    # Draw Nitro
    nitro_top = MARGIN_TOP + ICON_SIZE[1] + SPACING
    for i in range(nitro):
        x = screen_width - MARGIN_RIGHT - (i + 1) * ICON_SIZE[0] - (i * SPACING)
        y = nitro_top
        screen.blit(nitro_img, (x, y))

def check_collision(player_x, player_y, player_width, player_height, enemy_x, enemy_y, enemy_width, enemy_height):

    player_rect = pygame.Rect(player_x, player_y, player_width, player_height)
    enemy_rect = pygame.Rect(enemy_x, enemy_y, enemy_width, enemy_height)
    
    return player_rect.colliderect(enemy_rect)


def create_nitro_item(lane_centers):
    # randomly spawns nitro
    if random.random() < NITRO_SPAWN_CHANCE:
        lane = random.randrange(3)
        nitro_x = lane_centers[lane] - NITRO_ITEM_SIZE[0] / 2
        nitro_y = -NITRO_ITEM_SIZE[1]
        return {"x": nitro_x, "y": nitro_y, "active": True}
    return None


def draw_nitro_item(screen, nitro_item):
    # drawing the nitro
    if nitro_pickup_img is None:
        init_assets()
        
    if nitro_item and nitro_item["active"]:
        screen.blit(nitro_pickup_img, (nitro_item["x"], nitro_item["y"]))