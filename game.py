import pygame, random, json, math, os
from utils import SCREEN_WIDTH, SCREEN_HEIGHT, LANE_POSITIONS
from enemy import EnemyCar

class HighwayRush:
    """Handles core gameplay mechanics like player movement, collisions, scoring."""
    def __init__(self, player_image, enemy_images, enemy_speed, move_speed, crash_sound, highscore_file):
        self.player_image = player_image
        self.enemy_images = enemy_images
        self.enemy_speed = enemy_speed
        self.move_speed = move_speed
        self.crash_sound = crash_sound
        self.highscore_file = highscore_file
        self.highscore = 0
        if os.path.exists(highscore_file):
            try:
                self.highscore = json.load(open(highscore_file)).get("highscore", 0)
            except:
                pass

        self.reset()

    def reset(self):
        self.score = 0
        self.player_y = SCREEN_HEIGHT - 220
        self.target_x = LANE_POSITIONS[1] - 45
        self.player_x = self.target_x
        self.enemies = []
        self.time = 0.0

    def start_round(self):
        """Spawn initial enemies"""
        self.enemies.clear()
        used = []
        for _ in range(2):
            img = random.choice(self.enemy_images)
            e = EnemyCar(img, self.enemy_speed)
            e.reset(used)
            used.append(e.lane)
            self.enemies.append(e)

    def update(self, screen):
        """Handles gameplay updates each frame"""
        if abs(self.player_x - self.target_x) > 2:
            self.player_x += self.move_speed if self.player_x < self.target_x else -self.move_speed
        else:
            self.player_x = self.target_x

        # Draw the player and enemy cars to show movement on the road
        for enemy in self.enemies:
            if enemy.move():
                self.score += 1
                used = [e.lane for e in self.enemies if e != enemy]
                enemy.image = random.choice(self.enemy_images)
                enemy.reset(used)
            enemy.draw(screen)
        screen.blit(self.player_image, (self.player_x, self.player_y))

        # Collision check
        player_rect = pygame.Rect(self.player_x, self.player_y, *self.player_image.get_size())
        if any(player_rect.colliderect(e.rect()) for e in self.enemies):
            if self.crash_sound:
                try:
                    self.crash_sound.play()
                except:
                    pass
            self.highscore = max(self.highscore, self.score)
            pass  # disable saving for web
            return True  # collision = game over
        return False
