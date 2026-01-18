import pygame
import sys
import math

pygame.init()

# ===== SCREEN =====
WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Fairly Unfair — Master Edition")
clock = pygame.time.Clock()

# ===== COLORS =====
WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,0,0)
GREEN = (0,255,0)
BLUE = (0,0,255)
YELLOW = (255, 230, 0)
SKY = (135, 206, 235)

# ===== PLAYER =====
player = pygame.Rect(100, 350, 40, 40)
velocity_y = 0
GRAVITY = 0.8
JUMP = -14
blink = False
blink_timer = 0

# ===== GAME STATE =====
level = 1
lives = 3
score = 0

spawn_points = {
    1: (100, 350),
    2: (100, 300),
    3: (100, 250)
}

# ===== LEVEL DATA (NO RANDOMNESS) =====
levels = {
    1: {
        "ground": pygame.Rect(0, 400, 900, 100),
        "spikes": [pygame.Rect(300, 370, 40, 30),
                   pygame.Rect(500, 370, 40, 30)],
        "moving_traps": [(650, 350, 50, 20, 40)],  # (x, y, w, h, amplitude)
        "enemy_positions": [(400, 350)],
        "finish": pygame.Rect(820, 360, 50, 40)
    },

    2: {
        "ground": pygame.Rect(0, 350, 900, 150),
        "spikes": [pygame.Rect(250, 320, 40, 30),
                   pygame.Rect(450, 320, 40, 30),
                   pygame.Rect(650, 320, 40, 30)],
        "moving_traps": [(550, 300, 60, 20, 60)],
        "enemy_positions": [(350, 300), (700, 300)],
        "finish": pygame.Rect(820, 310, 50, 40)
    },

    3: {
        "ground": pygame.Rect(0, 300, 900, 200),
        "spikes": [pygame.Rect(200, 270, 40, 30),
                   pygame.Rect(400, 270, 40, 30),
                   pygame.Rect(600, 270, 40, 30),
                   pygame.Rect(750, 270, 40, 30)],
        "moving_traps": [(500, 240, 70, 20, 80)],
        "enemy_positions": [(300, 250), (600, 250)],
        "finish": pygame.Rect(820, 260, 50, 40)
    }
}

# ===== ENEMY CLASS (PATTERN-BASED) =====
class Enemy:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 40)
        self.direction = 1
        self.speed = 2

    def move(self):
        self.rect.x += self.speed * self.direction
        if self.rect.x > 700 or self.rect.x < 200:
            self.direction *= -1

    def draw(self):
        pygame.draw.rect(screen, YELLOW, self.rect)

# Create enemies per level
enemies = {lvl: [Enemy(x, y) for (x, y) in data["enemy_positions"]]
           for lvl, data in levels.items()}

# ===== RESET PLAYER =====
def reset_player():
    global velocity_y, blink, blink_timer
    x, y = spawn_points[level]
    player.x, player.y = x, y
    velocity_y = 0
    blink = True
    blink_timer = 60  # 1 second invincibility

# ===== BACKGROUND OFFSET (simple animation) =====
bg_offset = 0

# ===== GAME LOOP =====
reset_player()

while True:
    screen.fill(SKY)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()

    # ===== MOVEMENT =====
    if keys[pygame.K_RIGHT]:
        player.x += 5
    if keys[pygame.K_LEFT]:
        player.x -= 5

    if keys[pygame.K_SPACE] and player.bottom >= levels[level]["ground"].top:
        velocity_y = JUMP

    velocity_y += GRAVITY
    player.y += velocity_y

    # Ground collision
    ground = levels[level]["ground"]
    if player.bottom >= ground.top:
        player.bottom = ground.top

    # ===== BACKGROUND MOVE (visual polish) =====
    bg_offset = (bg_offset + 1) % WIDTH
    pygame.draw.rect(screen, (100, 180, 255), (bg_offset, 0, 200, HEIGHT))
    pygame.draw.rect(screen, (110, 190, 255), (bg_offset - WIDTH, 0, 200, HEIGHT))

    # ===== TRAPS =====
    time = pygame.time.get_ticks() / 500

    for x, y, w, h, amp in levels[level]["moving_traps"]:
        trap = pygame.Rect(x, y + int(amp * math.sin(time)), w, h)
        pygame.draw.rect(screen, RED, trap)

        if not blink and player.colliderect(trap):
            lives -= 1
            reset_player()

    for spike in levels[level]["spikes"]:
        pygame.draw.rect(screen, RED, spike)
        if not blink and player.colliderect(spike):
            lives -= 1
            reset_player()

    # ===== ENEMIES =====
    for enemy in enemies[level]:
        enemy.move()
        enemy.draw()
        if not blink and player.colliderect(enemy.rect):
            lives -= 1
            reset_player()

    # ===== FINISH LINE =====
    finish = levels[level]["finish"]
    pygame.draw.rect(screen, GREEN, finish)

    if player.colliderect(finish):
        score += 100
        level += 1
        if level > 3:
            level = 1
            score += 500  # Bonus for beating game
        reset_player()

    # ===== PLAYER DRAW + BLINK =====
    if blink:
        blink_timer -= 1
        if blink_timer <= 0:
            blink = False

    if not blink or blink_timer % 10 < 5:
        pygame.draw.rect(screen, BLUE, player)

    # ===== UI =====
    font = pygame.font.Font(None, 30)
    hud = font.render(f"Level: {level}  Lives: {lives}  Score: {score}", True, BLACK)
    screen.blit(hud, (20, 20))

    if lives <= 0:
        text = font.render("GAME OVER — Press R", True, RED)
        screen.blit(text, (350, 200))
        if keys[pygame.K_r]:
            lives = 3
            score = 0
            level = 1
            reset_player()

    pygame.draw.rect(screen, BLACK, ground)
    pygame.display.flip()
    clock.tick(60)

