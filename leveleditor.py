import pygame
import json
import os

pygame.init()

WIDTH, HEIGHT = 800, 600
TILE_SIZE = 40
ROWS, COLS = HEIGHT // TILE_SIZE, WIDTH // TILE_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Level Editor")

stone_img = pygame.image.load("resources/stone brick.png")
stone_img = pygame.transform.scale(stone_img, (TILE_SIZE, TILE_SIZE))

spike_img = pygame.image.load("resources/spike.png")
spike_img = pygame.transform.scale(spike_img, (TILE_SIZE, TILE_SIZE))

TILE_TYPES = {
    1: {"name": "Brick", "image": stone_img},
    2: {"name": "Spike", "image": spike_img}
}

grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
selected_tile = 1
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)

def draw_grid():
    for row in range(ROWS):
        for col in range(COLS):
            if grid[row][col] != 0:
                tile_id = grid[row][col]
                screen.blit(TILE_TYPES[tile_id]["image"], (col * TILE_SIZE, row * TILE_SIZE))
            pygame.draw.rect(screen, (50, 50, 50), (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE), 1)

def draw_preview():
    preview_rect = pygame.Rect(10, 10, 120, 60)
    pygame.draw.rect(screen, (255, 255, 255), preview_rect)
    pygame.draw.rect(screen, (0, 0, 0), preview_rect, 2)

    screen.blit(TILE_TYPES[selected_tile]["image"], (20, 20))
    label = font.render(TILE_TYPES[selected_tile]["name"], True, (0, 0, 0))
    screen.blit(label, (60, 25))

def save_level():
    with open("level.json", "w") as f:
        json.dump(grid, f)

def load_level():
    global grid
    if os.path.exists("level.json"):
        with open("level.json", "r") as f:
            grid = json.load(f)

running = True
while running:
    screen.fill((200, 200, 200))
    draw_grid()
    draw_preview()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                selected_tile = 1
            if event.key == pygame.K_2:
                selected_tile = 2
            if event.key == pygame.K_s:
                save_level()
            if event.key == pygame.K_l:
                load_level()

        if pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()
            col, row = mx // TILE_SIZE, my // TILE_SIZE
            if 0 <= row < ROWS and 0 <= col < COLS:
                grid[row][col] = selected_tile

        if pygame.mouse.get_pressed()[2]:
            mx, my = pygame.mouse.get_pos()
            col, row = mx // TILE_SIZE, my // TILE_SIZE
            if 0 <= row < ROWS and 0 <= col < COLS:
                grid[row][col] = 0

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
