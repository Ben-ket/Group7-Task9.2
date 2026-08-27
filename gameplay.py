import pygame


ICON_SIZE = (35, 35)
MARGIN_RIGHT = 20
MARGIN_TOP = 20
SPACING = 10

heart_img = None
nitro_img = None

def init_assets():
    # loads and scales images
    global heart_img, nitro_img
    
    
    raw_heart = pygame.image.load("imgs/live.png").convert_alpha()
    raw_nitro = pygame.image.load("imgs/nitro.png").convert_alpha()
    
    heart_img = pygame.transform.scale(raw_heart, ICON_SIZE)
    nitro_img = pygame.transform.scale(raw_nitro, ICON_SIZE)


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