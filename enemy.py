import pygame, random
from utils import SCREEN_HEIGHT, LANE_POSITIONS

class EnemyCar:
    def __init__(self, image, speed):
        self.image = image
        self.width, self.height = image.get_size()
        self.speed = speed
        self.reset([])

    def reset(self, used_lanes):
        free_lanes = [lane for lane in [0, 1, 2] if lane not in used_lanes]
        self.lane = random.choice(free_lanes if free_lanes else [0, 1, 2])
        self.x = LANE_POSITIONS[self.lane] - self.width // 2
        self.y = random.randint(-800, -300)

    def move(self):
        self.y += self.speed
        return self.y > SCREEN_HEIGHT + 100

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
