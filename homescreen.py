import pygame, time

pygame.init()
screen = pygame.display.set_mode((800, 400))
pygame.display.set_caption("Puppy Walk + Double-Tap Dash")
clock = pygame.time.Clock()

sheet = pygame.image.load("puppy sprite sheet.png").convert_alpha()

rows = {"walk": 8, "dash": 5, "jump": 7, "hurt": 6}
frame_h = sheet.get_height() // 4

def get_frames(row, n):
    fw = sheet.get_width() // n
    return [sheet.subsurface(pygame.Rect(i*fw, row*frame_h, fw, frame_h)) for i in range(n)]

walk_frames = get_frames(0, rows["walk"])
dash_frames = get_frames(1, rows["dash"])

x, y = 100, 250
speed, dash_speed = 3, 8
direction = 1
state = "idle"
frame_index = 0.0

last_tap = {pygame.K_LEFT: 0.0, pygame.K_RIGHT: 0.0}
double_tap_threshold = 0.3
dash_timer = 0.0
dash_duration = 0.22

running = True
while running:
    dt = clock.tick(60) / 1000.0
    screen.fill((255, 255, 255))

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_LEFT, pygame.K_RIGHT):
            now = time.time()
            if now - last_tap[e.key] <= double_tap_threshold:
                dash_timer = dash_duration
                direction = 1 if e.key == pygame.K_RIGHT else -1
                last_tap[e.key] = 0.0
            else:
                last_tap[e.key] = now

    keys = pygame.key.get_pressed()
    move = 0
    if dash_timer > 0:
        move = dash_speed if direction == 1 else -dash_speed
        dash_timer = max(0.0, dash_timer - dt)
    else:
        if keys[pygame.K_RIGHT]:
            direction = 1
            move += speed
        if keys[pygame.K_LEFT]:
            direction = -1
            move -= speed

    x += move
    x = max(0, min(x, 800 - walk_frames[0].get_width()))

    if dash_timer > 0:
        state = "dash"
    elif move != 0:
        state = "walk"
    else:
        state = "idle"

    if state == "walk":
        frames = walk_frames
        frame_index = (frame_index + 0.2) % len(frames)
    elif state == "dash":
        frames = dash_frames
        frame_index = (frame_index + 0.4) % len(frames)
    else:
        frames = [walk_frames[0]]
        frame_index = 0.0

    frame = frames[int(frame_index)]
    if direction == -1:
        frame = pygame.transform.flip(frame, True, False)
    screen.blit(frame, (x, y))

    pygame.display.flip()

pygame.quit()
