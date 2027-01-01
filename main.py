"""Blue Ball Survivor: survive as long as possible. Needs pygame."""
import math
import random
import pygame

WIDTH, HEIGHT, GRID = 900, 600, 50
BLACK, GRID_COLOR = (0, 0, 0), (35, 35, 45)
BLUE, RED, YELLOW = (40, 130, 255), (230, 50, 50), (255, 220, 60)
WHITE, GRAY = (240, 240, 240), (150, 150, 160)


def new_game():
    return {
        "pos": pygame.Vector2(WIDTH / 2, HEIGHT / 2),
        "hp": 100, "xp": 0, "level": 1, "next_xp": 5,
        "damage": 1, "delay": 0.35, "guns": 1,
        "bullets": [], "enemies": [],
        "time": 0.0, "shot_timer": 0.0, "spawn_timer": 0.0,
        "choosing": False,
    }


def spawn_enemy(g):
    # Appear just outside a random edge of the screen
    if random.random() < 0.5:
        pos = pygame.Vector2(random.choice([-20, WIDTH + 20]), random.uniform(0, HEIGHT))
    else:
        pos = pygame.Vector2(random.uniform(0, WIDTH), random.choice([-20, HEIGHT + 20]))
    hp = 1 + int(g["time"] // 30)
    speed = random.uniform(60, 100) + g["time"] * 0.5
    g["enemies"].append({"pos": pos, "hp": hp, "speed": min(speed, 200)})


def upgrade(g, choice):
    if choice == 1:
        g["delay"] = max(0.08, g["delay"] * 0.8)
    elif choice == 2:
        g["damage"] += 1
    else:
        g["guns"] = min(7, g["guns"] + 1)
    g["choosing"] = False


def update(g, dt):
    keys = pygame.key.get_pressed()
    move = pygame.Vector2(
        (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]),
        (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP]),
    )
    if move.length_squared():
        g["pos"] += move.normalize() * 250 * dt
    g["pos"].x = max(18, min(WIDTH - 18, g["pos"].x))
    g["pos"].y = max(18, min(HEIGHT - 18, g["pos"].y))
    g["time"] += dt

    # Shooting: hold the left mouse button
    g["shot_timer"] -= dt
    if pygame.mouse.get_pressed()[0] and g["shot_timer"] <= 0:
        aim = pygame.Vector2(pygame.mouse.get_pos()) - g["pos"]
        if aim.length_squared():
            aim = aim.normalize()
            for i in range(g["guns"]):
                d = aim.rotate((i - (g["guns"] - 1) / 2) * 10)
                g["bullets"].append({"pos": g["pos"] + d * 35, "vel": d * 550})
            g["shot_timer"] = g["delay"]

    g["spawn_timer"] -= dt
    if g["spawn_timer"] <= 0:
        spawn_enemy(g)
        g["spawn_timer"] = max(0.25, 1.2 - g["time"] * 0.01)

    for b in g["bullets"][:]:
        b["pos"] += b["vel"] * dt
        if not (0 <= b["pos"].x <= WIDTH and 0 <= b["pos"].y <= HEIGHT):
            g["bullets"].remove(b)
            continue
        for e in g["enemies"]:
            if b["pos"].distance_to(e["pos"]) < 18:
                e["hp"] -= g["damage"]
                g["bullets"].remove(b)
                if e["hp"] <= 0:
                    g["enemies"].remove(e)
                    g["xp"] += 1
                break

    for e in g["enemies"][:]:
        to_player = g["pos"] - e["pos"]
        if to_player.length_squared():
            e["pos"] += to_player.normalize() * e["speed"] * dt
        if e["pos"].distance_to(g["pos"]) < 32:
            g["hp"] -= 10
            g["enemies"].remove(e)

    if g["xp"] >= g["next_xp"]:
        g["xp"] -= g["next_xp"]
        g["level"] += 1
        g["next_xp"] += 4
        g["choosing"] = True


def draw(screen, font, big, g):
    screen.fill(BLACK)
    for x in range(0, WIDTH, GRID):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, GRID):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (WIDTH, y))

    for b in g["bullets"]:
        pygame.draw.circle(screen, YELLOW, b["pos"], 4)
    for e in g["enemies"]:
        pygame.draw.circle(screen, RED, e["pos"], 14)

    # Rectangle gun, turned toward the mouse
    aim = pygame.Vector2(pygame.mouse.get_pos()) - g["pos"]
    d = aim.normalize() if aim.length_squared() else pygame.Vector2(1, 0)
    side = pygame.Vector2(-d.y, d.x) * 6
    start, end = g["pos"] + d * 8, g["pos"] + d * 36
    pygame.draw.polygon(screen, GRAY, [start + side, end + side, end - side, start - side])
    pygame.draw.circle(screen, BLUE, g["pos"], 18)

    hud = f"HP {max(0, g['hp'])}   Level {g['level']}   XP {g['xp']}/{g['next_xp']}   Time {int(g['time'])}s"
    screen.blit(font.render(hud, True, WHITE), (12, 10))

    lines = []
    if g["hp"] <= 0:
        lines = ["GAME OVER", f"You survived {int(g['time'])} seconds", "Press R to restart"]
    elif g["choosing"]:
        lines = ["LEVEL UP!", "1: Shoot faster", "2: Stronger bullets", "3: Extra bullet"]
    for i, text in enumerate(lines):
        img = (big if i == 0 else font).render(text, True, WHITE)
        screen.blit(img, img.get_rect(center=(WIDTH / 2, 200 + i * 50)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Blue Ball Survivor")
    clock = pygame.time.Clock()
    font, big = pygame.font.Font(None, 32), pygame.font.Font(None, 64)
    g, running = new_game(), True
    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if g["hp"] <= 0 and event.key == pygame.K_r:
                    g = new_game()
                elif g["choosing"] and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    upgrade(g, event.key - pygame.K_0)
        if g["hp"] > 0 and not g["choosing"]:
            update(g, dt)
        draw(screen, font, big, g)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
