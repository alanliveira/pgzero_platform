from pygame import Rect
from pgzero.actor import Actor
from pgzero.keyboard import keyboard

from pgzero.screen import Screen
from pgzero import clock
from pgzero import music

import math

WIDTH   = 1024
HEIGHT  = 768
TITLE   = "PGZero Platform"

TILE_SIZE = 24

GRAVITY = 1_000.0
PLAYER_SPEED = 500
PLAYER_JUMP_SPEED = 500

FLOOR_Y = HEIGHT - (TILE_SIZE * 2)

class Player(Actor):
    def __init__(self, image, initial_x, initial_y):
        super().__init__(image)
        self.x = initial_x
        self.y = initial_y
        self.vy = 0
        self.on_ground = False
        self.alive = True
        self.spawn_x = initial_x
        self.spawn_y = initial_y
        self.respawn_timer = 0.0

    def draw(self):
        if self.alive:
            super().draw()

    def update(self, delta):
        if not getattr(self, 'alive', True):
            if self.respawn_timer > 0:
                self.respawn_timer -= delta
            else:
                self.x = self.spawn_x
                self.y = self.spawn_y
                self.vy = 0
                self.on_ground = False
                self.alive = True
                # restart background music on respawn
                music.play('background')
            return

        dx = 0.0
        if keyboard.left or keyboard.a:
            dx -= PLAYER_SPEED * delta
        if keyboard.right or keyboard.d:
            dx += PLAYER_SPEED * delta

        if dx != 0.0:
            new_x = self.x + dx
            left = self.x - (self.width / 2)
            right = self.x + (self.width / 2)
            new_left = new_x - (self.width / 2)
            new_right = new_x + (self.width / 2)
            top = self.y - (self.height / 2)
            bottom = self.y + (self.height / 2)

            collided = False
            for plat in platforms:
                # vertical overlap check
                if bottom > plat.top() and top < plat.bottom():
                    # moving right into platform's left side
                    if dx > 0 and right <= plat.left() and new_right >= plat.left():
                        new_x = plat.left() - (self.width / 2)
                        collided = True
                        break
                    # moving left into platform's right side
                    if dx < 0 and left >= plat.right() and new_left <= plat.right():
                        new_x = plat.right() + (self.width / 2)
                        collided = True
                        break

            self.x = new_x

        # Jump (only when on ground)
        if (keyboard.space or keyboard.up or keyboard.w) and self.on_ground:
            self.vy = -PLAYER_JUMP_SPEED
            self.on_ground = False

        self.vy += GRAVITY * delta

        prev_bottom = self.y + (self.height / 2)
        new_y = self.y + self.vy * delta
        new_bottom = new_y + (self.height / 2)

        landed = False
        for plat in platforms:
            if self.vy >= 0:
                if prev_bottom <= plat.top() and new_bottom >= plat.top():
                    # Check horizontal overlap
                    left = self.x - (self.width / 2)
                    right = self.x + (self.width / 2)
                    if right > plat.left() and left < plat.right():
                        # Land on platform
                        self.y = plat.top() - (self.height / 2)
                        self.vy = 0
                        self.on_ground = True
                        landed = True
                        break

        if not landed:
            # Apply vertical movement
            self.y = new_y
            # Floor collision
            if self.y + (self.height / 2) > FLOOR_Y:
                self.y = FLOOR_Y - (self.height / 2)
                self.vy = 0
                self.on_ground = True

    def fire(self, origin_x, origin_y, target_x, target_y):
        proj = Projectile(origin_x, origin_y, target_x, target_y)
        projectiles.append(proj)
        # play gun sound when projectile spawns
        sounds.gun.play()

class Platform:
    def __init__(self, x, y, w, h, color=(0, 0, 50)):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.color = color

    def left(self):
        return self.x

    def right(self):
        return self.x + self.w

    def top(self):
        return self.y

    def bottom(self):
        return self.y + self.h

    def draw(self):
        new_screen().draw.filled_rect(Rect((self.x, self.y), (self.w, self.h)), self.color) # type: ignore

class Projectile:
    def __init__(self, x, y, target_x, target_y, speed=900, radius=4, color=(255,200,0)):
        self.x = x
        self.y = y
        dx = target_x - x
        dy = target_y - y
        dist = math.hypot(dx, dy) or 1.0
        self.vx = dx / dist * speed
        self.vy = dy / dist * speed
        self.radius = radius
        self.color = color
        self.alive = True

    def update(self, delta):
        self.x += self.vx * delta
        self.y += self.vy * delta
        # Destroy when outside the screen bounds
        if (self.x < -self.radius or self.x > WIDTH + self.radius or
                self.y < -self.radius or self.y > HEIGHT + self.radius):
            self.alive = False

    def draw(self):
        new_screen().blit('gun', (self.x, self.y)) # type: ignore

class Enemy:
    def __init__(self, platform, x_on_platform, w=28, h=36, speed=120, color=(180,40,40)):
        self.platform = platform
        self.w = w
        self.h = h
        # x_on_platform is offset from platform.left()
        self.x = platform.left() + x_on_platform
        self.y = platform.top() - (self.h / 2)
        self.vx = speed
        self.color = color
        self.alive = True

    def left(self):
        return self.x - (self.w / 2)

    def right(self):
        return self.x + (self.w / 2)

    def top(self):
        return self.y - (self.h / 2)

    def bottom(self):
        return self.y + (self.h / 2)

    def update(self, delta):
        if not self.alive:
            return
        self.x += self.vx * delta
        # clamp to platform edges and reverse
        if self.left() <= self.platform.left():
            self.x = self.platform.left() + (self.w / 2)
            self.vx = abs(self.vx)
        if self.right() >= self.platform.right():
            self.x = self.platform.right() - (self.w / 2)
            self.vx = -abs(self.vx)

    def draw(self):
        if not self.alive:
            return
        new_screen().blit('enemy', (self.x, self.y))

player = Player("player", 300, 300)
# background tile actor (used to get tile size for tiling)
bg_tile = Actor('background')
# start background music looping
music.play('background')

def new_screen():
    global screen # type: ignore
    return Screen(screen.surface) # type: ignore

projectiles = []
enemies = []
kill_count = 0
platforms = [
    Platform(0, 0, 30, HEIGHT),
    Platform(WIDTH - 30, 0, 30, HEIGHT),
    Platform(760, 620, 200, 16),
    Platform(560, 520, 200, 16),
    Platform(360, 420, 200, 16),
    Platform(160, 320, 200, 16),
    Platform(0, FLOOR_Y, WIDTH, TILE_SIZE * 2, color=(30, 100, 30)),
]

def spawn_enemies_on_platforms():
    for plat in platforms:
        width = plat.right() - plat.left()
        # spawn only on sufficiently wide platforms (ignore walls)
        if width > 64:
            # only spawn if this platform doesn't already have a living enemy
            has_enemy = False
            for e in enemies:
                if e.alive and e.platform is plat:
                    has_enemy = True
                    break
            if not has_enemy:
                spawn_x = int(width * 0.25)
                enemies.append(Enemy(plat, spawn_x))

def draw():
    # Draw tiled background across the whole screen
    tile_w = bg_tile.width
    tile_h = bg_tile.height
    for y in range(0, HEIGHT, tile_h):
        for x in range(0, WIDTH, tile_w):
            new_screen().blit('background', (x, y))

    for p in platforms:
        p.draw()

    for e in enemies:
        e.draw()

    player.draw()
    for proj in projectiles:
        proj.draw()
    # Draw kill counter
    new_screen().draw.text(f"Kills: {kill_count}", (10, 10), color="white", fontsize=28)
    # Game over message when player is dead
    if not getattr(player, 'alive', True):
        # shadow
        new_screen().draw.text("GAME OVER", center=(WIDTH//2 + 2, HEIGHT//2 + 2), color="black", fontsize=96)
        new_screen().draw.text("GAME OVER", center=(WIDTH//2, HEIGHT//2), color="red", fontsize=96)

def update(delta):
    global kill_count
    player.update(delta)

    for proj in projectiles:
        proj.update(delta)

    projectiles[:] = [p for p in projectiles if p.alive]

    for e in enemies:
        e.update(delta)

    clock.schedule(spawn_enemies_on_platforms, 5.0)

    for proj in projectiles:
        if not proj.alive:
            continue
        for e in enemies:
            if not e.alive:
                continue

            is_left = proj.x < e.left()
            is_right = proj.x > e.right()
            is_top = proj.y < e.top()
            is_bottom = proj.y > e.bottom()

            if not (is_left or is_right or is_top or is_bottom):
                sounds.explosion.play()
                e.alive = False
                proj.alive = False
                kill_count += 1
                break

    if getattr(player, 'alive', True):
        pleft = player.x - (player.width / 2)
        pright = player.x + (player.width / 2)
        ptop = player.y - (player.height / 2)
        pbot = player.y + (player.height / 2)
        for e in enemies:
            if not e.alive:
                continue
            if not (pright < e.left() or pleft > e.right() or pbot < e.top() or ptop > e.bottom()):
                # player hit: mark dead, start respawn timer (5s) and reset kills
                player.alive = False
                # stop music on game over
                music.stop()
                player.respawn_timer = 5.0
                kill_count = 0
                break

def on_mouse_down(pos):
    # Only fire when player is alive
    if getattr(player, 'alive', True):
        player.fire(player.x, player.y, pos[0], pos[1])
