import pygame
import os
import json

pygame.init()

# Screen
WIDTH, HEIGHT = 800, 600
TILE_SIZE = 40
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Character + Level + Spikes")

clock = pygame.time.Clock()

# Resource folder
resource_path = os.path.join(os.path.dirname(__file__), "resources")

# Tiles
stone_img = pygame.image.load(os.path.join(resource_path, "stone brick.png"))
stone_img = pygame.transform.scale(stone_img, (TILE_SIZE, TILE_SIZE))

spike_img = pygame.image.load(os.path.join(resource_path, "spike.png"))
spike_img = pygame.transform.scale(spike_img, (TILE_SIZE, TILE_SIZE))

TILE_TYPES = {
    1: {"name": "Stone Brick", "image": stone_img},
    2: {"name": "Spike", "image": spike_img}
}

# Load level.json
grid = []
if os.path.exists("level.json"):
    with open("level.json", "r") as f:
        grid = json.load(f)

ROWS, COLS = len(grid), len(grid[0]) if grid else (HEIGHT // TILE_SIZE, WIDTH // TILE_SIZE)

def draw_grid():
    for row in range(ROWS):
        for col in range(COLS):
            if grid[row][col] != 0:
                tile_id = grid[row][col]
                screen.blit(TILE_TYPES[tile_id]["image"], (col * TILE_SIZE, row * TILE_SIZE))

# Character animations
animations = {
    "idle": ['idle (1).png', 'idle (2).png', 'idle (3).png', 'idle (4).png'],
    "run": ['run (1).png', 'run (2).png', 'run (3).png', 'run (4).png', 'run (5).png', 'run (6).png'],
    "jump": ['run (3).png'],
    "attack": ['attack1 (1).png', 'attack1 (2).png', 'attack1 (3).png', 'attack1 (4).png'],
    "hurt": ['hurt (1).png', 'hurt (2).png'],
    "death": ['death1.png', 'death2.png', 'death3.png', 'death4.png'],  # NEW
}

frames = {state: [pygame.image.load(os.path.join(resource_path, f)).convert_alpha() for f in files]
          for state, files in animations.items()}

# Spawn dog 2 blocks above ground
ground_y = 0
for row in range(ROWS - 1, -1, -1):  # bottom to top
    if 1 in grid[row]:
        ground_y = row * TILE_SIZE
        break

x, y = 100, ground_y - (2 * TILE_SIZE)
velocity_x = 5
jumping = False
jump_velocity = 15
gravity = 1
y_velocity = 0
facing_right = True

# Health
health = 3
alive = True
damage_cooldown = 0
hurt_timer = 0
dying = False  # NEW

# Animation control
current_state = "idle"
prev_state = "idle"
frame_index = 0
frame_timer = 0
frame_delay = 8
attacking = False

running = True
while running:
    clock.tick(60)
    screen.fill((50, 50, 50))

    draw_grid()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if alive and not dying and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not attacking and hurt_timer == 0:
            attacking = True
            current_state = "attack"
            frame_index = 0
            frame_timer = 0

    keys = pygame.key.get_pressed()

    if alive and not attacking and hurt_timer == 0 and not dying:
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

        # Apply gravity
        y += y_velocity
        if jumping:
            current_state = "jump"
        y_velocity += gravity

        if current_state != prev_state:
            frame_index = 0
            frame_timer = 0

    # If hurt → only gravity applies
    if hurt_timer > 0 and not dying:
        y += y_velocity
        y_velocity += gravity
        current_state = "hurt"
        hurt_timer -= 1
        if hurt_timer == 0:
            current_state = "idle"

    # Animation update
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
            if frame_index >= len(frames["death"]):  # stay on last frame
                frame_index = len(frames["death"]) - 1
        else:
            frame_index %= len(frames[current_state])

    # Get current frame
    frame = frames[current_state][frame_index % len(frames[current_state])]
    if not facing_right:
        frame = pygame.transform.flip(frame, True, False)

    # Custom dog collision box (feet area only)
    dog_rect = pygame.Rect(x + 10, y + frame.get_height() - 30, frame.get_width() - 20, 30)

    # --- COLLISIONS WITH STONE BRICKS ---
    on_ground = False
    if not dying:
        for row in range(ROWS):
            for col in range(COLS):
                if grid[row][col] == 1:
                    stone_rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if dog_rect.colliderect(stone_rect):
                        if y_velocity > 0:
                            y = stone_rect.top - frame.get_height() + 30
                            y_velocity = 0
                            jumping = False
                            on_ground = True
        if not on_ground:
            jumping = True

    # --- COLLISIONS WITH SPIKES ---
    if alive and damage_cooldown == 0 and hurt_timer == 0 and not dying:
        for row in range(ROWS):
            for col in range(COLS):
                if grid[row][col] == 2:
                    spike_rect = pygame.Rect(col * TILE_SIZE + 10, row * TILE_SIZE + 10, TILE_SIZE - 20, TILE_SIZE - 10)
                    if dog_rect.colliderect(spike_rect):
                        health -= 1
                        damage_cooldown = 30
                        hurt_timer = 20
                        y_velocity = -8
                        if facing_right:
                            x -= 50
                        else:
                            x += 50
                        if health <= 0:
                            alive = False
                            dying = True
                            current_state = "death"
                            frame_index = 0
                            frame_timer = 0

    if damage_cooldown > 0:
        damage_cooldown -= 1

    # Draw character
    screen.blit(frame, (x, y))

    # Draw health bar
    if not dying:
        for i in range(health):
            pygame.draw.rect(screen, (255, 0, 0), (10 + i * 35, 10, 30, 30))

    pygame.display.flip()

pygame.quit()
