import pygame, os

SCREEN_WIDTH, SCREEN_HEIGHT = 500, 900
FPS = 60
LANE_POSITIONS = [120, 250, 380]
ASSETS = os.path.join(os.path.dirname(__file__), "assets")


def asset_path(*parts):
    return os.path.join(ASSETS, *parts)

def load_image(name, size=None, alpha=True):
    path = asset_path(name)
    if not os.path.exists(path):
        surf = pygame.Surface(size or (50, 50), pygame.SRCALPHA if alpha else 0)
        surf.fill((120, 120, 120, 255))
        return surf
    img = pygame.image.load(path)
    img = img.convert_alpha() if alpha else img.convert()
    if size:
        img = pygame.transform.smoothscale(img, size)
    return img
