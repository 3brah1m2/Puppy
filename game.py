import pygame
import os
import json

pygame.init()

# Screen setup
WIDTH, HEIGHT = 800, 600
TILE_SIZE = 40
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Puppy?")
clock = pygame.time.Clock()

# Paths
resource_path = os.path.join(os.path.dirname(__file__), "resources")

# Menu assets
bg_img = pygame.image.load(os.path.join(resource_path, "bg.png"))
bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))

start_img = pygame.image.load(os.path.join(resource_path, "start button.png"))
start_img = pygame.transform.scale(start_img, (250, 125))
start_rect = start_img.get_rect(center=(400, 450))

title = pygame.image.load(os.path.join(resource_path, "puppy.png"))
title = pygame.transform.scale(title, (600, 105))
title_rect = title.get_rect(center=(400, 250))

# Game assets
stone_img = pygame.image.load(os.path.join(resource_path, "stone brick.png"))
stone_img = pygame.transform.scale(stone_img, (TILE_SIZE, TILE_SIZE))
spike_img = pygame.image.load(os.path.join(resource_path, "spike.png"))
spike_img = pygame.transform.scale(spike_img, (TILE_SIZE, TILE_SIZE))

TILE_TYPES = {
    1: {"image": stone_img},
    2: {"image": spike_img}
}

animations = {
    "idle": ['idle (1).png', 'idle (2).png', 'idle (3).png', 'idle (4).png'],
    "run": ['run (1).png', 'run (2).png', 'run (3).png', 'run (4).png', 'run (5).png', 'run (6).png'],
    "jump": ['run (3).png'],
    "attack": ['attack1 (1).png', 'attack1 (2).png', 'attack1 (3).png', 'attack1 (4).png'],
    "hurt": ['hurt (1).png', 'hurt (2).png'],
    "death": ['death1.png', 'death2.png', 'death3.png', 'death4.png'],
}
frames = {state: [pygame.image.load(os.path.join(resource_path, f)).convert_alpha() for f in files]
          for state, files in animations.items()}

# Level handling
def make_empty_grid():
    return [[0 for _ in range(WIDTH // TILE_SIZE)] for _ in range(HEIGHT // TILE_SIZE)]

def load_level(filename):
    if os.path.exists(filename) and os.path.getsize(filename) > 0:
        try:
            with open(filename, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return make_empty_grid()
    else:
        grid = make_empty_grid()
        with open(filename, "w") as f:
            json.dump(grid, f)
        return grid

def build_collision_lists():
    global stone_rects, spike_rects
    stone_rects, spike_rects = [], []
    for row in range(ROWS):
        for col in range(COLS):
            if grid[row][col] == 1:
                stone_rects.append(pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
            elif grid[row][col] == 2:
                spike_rects.append(pygame.Rect(
                    col * TILE_SIZE + TILE_SIZE // 3,
                    row * TILE_SIZE + TILE_SIZE // 3,
                    TILE_SIZE // 3,
                    TILE_SIZE // 3
                ))

def switch_level(filename):
    global current_level, grid, ROWS, COLS
    current_level = filename
    grid = load_level(filename)
    ROWS, COLS = len(grid), len(grid[0])
    build_collision_lists()
    reset_player()

def reset_player():
    global x, y, y_velocity, jumping, alive, dying, current_state
    ground_y = HEIGHT
    for row in range(ROWS - 1, -1, -1):
        if 1 in grid[row]:
            ground_y = row * TILE_SIZE
            break
    x = 40
    y = -TILE_SIZE * 3
    y_velocity = 0
    jumping = True
    alive = True
    dying = False
    current_state = "jump"

def draw_grid():
    for row in range(ROWS):
        for col in range(COLS):
            if grid[row][col] != 0:
                tile_id = grid[row][col]
                screen.blit(TILE_TYPES[tile_id]["image"], (col * TILE_SIZE, row * TILE_SIZE))

# Player vars
x, y = 100, 100
velocity_x = 5
jumping = False
jump_velocity = 15
gravity = 1
y_velocity = 0
facing_right = True
alive = True
dying = False
current_state = "idle"
prev_state = "idle"
frame_index = 0
frame_timer = 0
frame_delay = 8
attacking = False

# Load first level
current_level = "level.json"
grid = load_level(current_level)
ROWS, COLS = len(grid), len(grid[0]) if grid else (HEIGHT // TILE_SIZE, WIDTH // TILE_SIZE)
stone_rects, spike_rects = [], []
build_collision_lists()
reset_player()

# States
menu = True
running = True

while running:
    clock.tick(60)

    if menu:
        screen.blit(bg_img, (0, 0))
        screen.blit(start_img, start_rect.topleft)
        screen.blit(title, title_rect.topleft)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if start_rect.collidepoint(event.pos):
                    menu = False
        pygame.display.update()

    else:
        screen.blit(bg_img, (0, 0))
        draw_grid()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if alive and not dying and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not attacking:
                attacking = True
                current_state = "attack"
                frame_index = 0
                frame_timer = 0

        keys = pygame.key.get_pressed()
        if alive and not attacking and not dying:
            prev_state = current_state
            current_state = "idle"
            if keys[pygame.K_LEFT]:
                x -= velocity_x
                current_state = "run"
                facing_right = False
            if keys[pygame.K_RIGHT]:
                x += velocity_x
                current_state = "run"
                facing_right = True
            if not jumping and keys[pygame.K_UP]:
                jumping = True
                y_velocity = -jump_velocity
            y += y_velocity
            if jumping:
                current_state = "jump"
            y_velocity += gravity
            if current_state != prev_state:
                frame_index = 0
                frame_timer = 0

        frame_timer += 1
        if frame_timer >= frame_delay:
            frame_timer = 0
            frame_index += 1
            if attacking and not dying:
                if frame_index >= len(frames["attack"]):
                    attacking = False
                    current_state = "idle"
                    frame_index = 0
            elif dying:
                if frame_index >= len(frames["death"]):
                    frame_index = len(frames["death"]) - 1
            else:
                frame_index %= len(frames[current_state])

        frame = frames[current_state][frame_index % len(frames[current_state])]
        if not facing_right:
            frame = pygame.transform.flip(frame, True, False)

        dog_rect = pygame.Rect(x + 10, y + frame.get_height() - 30, frame.get_width() - 20, 30)

        on_ground = False
        if not dying:
            for stone_rect in stone_rects:
                if dog_rect.colliderect(stone_rect):
                    if y_velocity > 0:
                        y = stone_rect.top - frame.get_height() + 30
                        y_velocity = 0
                        jumping = False
                        on_ground = True
            if not on_ground:
                jumping = True

        if alive and not dying:
            for spike_rect in spike_rects:
                if dog_rect.colliderect(spike_rect):
                    alive = False
                    dying = True
                    current_state = "death"
                    frame_index = 0
                    frame_timer = 0

        screen.blit(frame, (x, y))

        if x > WIDTH:
            if current_level == "level.json":
                switch_level("level2.json")
            elif current_level == "level2.json":
                switch_level("level3.json")
            elif current_level == "level3.json":
                switch_level("level4.json")
            elif current_level == "level4.json":
                switch_level("level5.json")
            elif current_level == "level5.json":
                switch_level("level.json")

        if dying and frame_index == len(frames["death"]) - 1:
            reset_player()

        pygame.display.flip()

pygame.quit()
