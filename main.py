import pygame, sys, os, math, json
from utils import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, load_image, LANE_POSITIONS, asset_path
from game import HighwayRush

pygame.init()

class GameApp:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Highway Rush")
        self.clock = pygame.time.Clock()
        self.time = 0.0

        # Backgrounds
        self.home_bg = load_image("home_backgrounnd.jpg", (SCREEN_WIDTH, SCREEN_HEIGHT), alpha=False)
        self.road_images = [load_image(f"{i}.jpg", (SCREEN_WIDTH, SCREEN_HEIGHT), False) for i in range(1, 5)]
        self.road_y1, self.road_y2 = 0, -SCREEN_HEIGHT
        self.scroll_speed = 7
        self.current_road = self.road_images[0]

        # UI
        self.title_img = load_image("title.png", (400, 120))
        self.start_btn = load_image("Start.png", (260, 110))
        self.quit_btn = load_image("Quit.jpg", (240, 90))
        self.restart_btn = load_image("Restart.jpg", (280, 110))
        self.resume_btn = load_image("Resume.png", (280, 110))
        self.select_car_img = load_image("selectCar.png", (300, 120))
        self.pause_img = load_image("GamePaused.png", (400, 150))
        self.over_img = load_image("GameOver.png", (400, 150))

        # Cars
        self.player_options = [load_image(f"choosable{i}.png", (90, 160), True) for i in range(1, 13)]
        self.enemy_options = [load_image(f"oncomming{i}.png", (90, 160), True) for i in range(1, 13)]

        # Sounds
        self.crash_sound = None
        for file in ["carcrash.ogg", "carcrash.wav", "carcrash.mp3", "carcrash.mp4"]:
            sound_path = asset_path(file)
            if os.path.exists(sound_path):
                try:
                    self.crash_sound = pygame.mixer.Sound(sound_path)
                    self.crash_sound.set_volume(0.8)
                    break
                except: pass

        try:
            pygame.mixer.init()
            for music in ["music.ogg", "music.wav", "music.mp3", "music.mp4"]:
                music_path = asset_path(music)
                if os.path.exists(music_path):
                    pygame.mixer.music.load(music_path)
                    pygame.mixer.music.set_volume(0.4)
                    pygame.mixer.music.play(-1)
                    break
        except: pass

        self.highscore_file = "highscore.json"
        self.highscore = 0
        if os.path.exists(self.highscore_file):
            try:
                self.highscore = json.load(open(self.highscore_file)).get("highscore", 0)
            except:
                pass

        # States
        self.state = "MENU"
        self.selected_car = self.player_options[0]
        self.game = None

    # UTILS
    def pulse(self, img, t, scale_amt=0.1, speed=3.0):
        scale = 1.0 + scale_amt * math.sin(t * speed)
        w, h = img.get_size()
        return pygame.transform.smoothscale(img, (int(w * scale), int(h * scale)))

    def draw_text(self, text, size, color, pos):
        font = pygame.font.SysFont("arial", size, bold=True)
        outline = font.render(text, True, (0, 0, 0))
        surface = font.render(text, True, color)
        for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
            self.screen.blit(outline, (pos[0]+dx, pos[1]+dy))
        self.screen.blit(surface, pos)

    def scroll_road(self):
        self.road_y1 += self.scroll_speed
        self.road_y2 += self.scroll_speed
        if self.road_y1 >= SCREEN_HEIGHT: self.road_y1 = -SCREEN_HEIGHT
        if self.road_y2 >= SCREEN_HEIGHT: self.road_y2 = -SCREEN_HEIGHT
        self.screen.blit(self.current_road, (0, self.road_y1))
        self.screen.blit(self.current_road, (0, self.road_y2))

    # STATES
    def draw_menu(self):
        self.screen.blit(self.home_bg, (0, 0))
        t = self.time
        title = self.pulse(self.title_img, t)
        start = self.pulse(self.start_btn, t+0.3)
        quitb = self.pulse(self.quit_btn, t+0.8)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 120)))

        #Added instruction text below the title image
        self.draw_text("Use A / D or ← / → keys to play", 26, (255, 255, 255), (SCREEN_WIDTH//2 - 170, 200))

        self.start_rect = start.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2+120))
        self.quit_rect = quitb.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2+240))
        self.screen.blit(start, self.start_rect)
        self.screen.blit(quitb, self.quit_rect)
        self.draw_text(f"High Score: {self.highscore}", 28, (255,255,255), (SCREEN_WIDTH//2-80, SCREEN_HEIGHT-60))

    def draw_select(self):
        self.screen.blit(self.home_bg, (0,0))
        select = self.pulse(self.select_car_img, self.time)
        self.screen.blit(select, select.get_rect(center=(SCREEN_WIDTH//2, 80)))
        self.car_boxes = []
        margin_x, margin_y = 40, 160
        gap_x, gap_y = 110, 170
        mx,my = pygame.mouse.get_pos()
        for r in range(3):
            for c in range(4):
                idx = r*4 + c
                if idx < len(self.player_options):
                    car = self.player_options[idx]
                    x = margin_x + c*gap_x
                    y = margin_y + r*gap_y
                    rect = car.get_rect(topleft=(x,y))
                    if rect.collidepoint(mx,my):
                        car = pygame.transform.smoothscale(car,(100,180))
                        rect = car.get_rect(center=rect.center)
                    self.car_boxes.append(rect)
                    self.screen.blit(car, rect)

    def draw_pause(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,160))
        self.screen.blit(overlay,(0,0))
        self.screen.blit(self.pause_img, self.pause_img.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2-220)))
        resume = self.pulse(self.resume_btn, self.time)
        quitb = self.pulse(self.quit_btn, self.time+1)
        self.resume_rect = resume.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.quit_pause_rect = quitb.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2+150))
        self.screen.blit(resume, self.resume_rect)
        self.screen.blit(quitb, self.quit_pause_rect)

    def draw_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,170))
        self.screen.blit(overlay, (0,0))
        self.screen.blit(self.over_img, self.over_img.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2-250)))
        self.draw_text(f"Score: {self.game.score}", 40, (255,255,255), (SCREEN_WIDTH//2-100, SCREEN_HEIGHT//2-60))
        self.draw_text(f"High Score: {self.game.highscore}", 36, (255,230,140), (SCREEN_WIDTH//2-120, SCREEN_HEIGHT//2-20))
        restart = self.pulse(self.restart_btn, self.time)
        quitb = self.pulse(self.quit_btn, self.time+0.5)
        self.restart_rect = restart.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2+140))
        self.quit_over_rect = quitb.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2+260))
        self.screen.blit(restart, self.restart_rect)
        self.screen.blit(quitb, self.quit_over_rect)

    # === MAIN LOOP ===
    def run(self):
        while True:
            dt = self.clock.tick(FPS)/1000.0
            self.time += dt
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx,my = pygame.mouse.get_pos()
                    if self.state == "MENU":
                        if self.start_rect.collidepoint(mx,my): self.state = "SELECT"
                        elif self.quit_rect.collidepoint(mx,my): pygame.quit(); sys.exit()
                    elif self.state == "SELECT":
                        for i,r in enumerate(self.car_boxes):
                            if r.collidepoint(mx,my):
                                self.selected_car = self.player_options[i]
                                enemy_imgs = [e for j,e in enumerate(self.enemy_options) if j!=i]
                                self.game = HighwayRush(self.selected_car, enemy_imgs, 9, 10.0, self.crash_sound, self.highscore_file)
                                self.game.start_round()
                                self.state = "PLAY"
                    elif self.state == "PAUSE":
                        if self.resume_rect.collidepoint(mx,my): self.state = "PLAY"
                        elif self.quit_pause_rect.collidepoint(mx,my): self.state = "MENU"
                    elif self.state == "OVER":
                        if self.restart_rect.collidepoint(mx,my): self.state = "SELECT"
                        elif self.quit_over_rect.collidepoint(mx,my): self.state = "MENU"
                if event.type == pygame.KEYDOWN:
                    if self.state == "PLAY":
                        if event.key in (pygame.K_LEFT, pygame.K_a):
                            center = self.game.player_x+45
                            lane = min(range(3), key=lambda i: abs(LANE_POSITIONS[i]-center))
                            if lane>0: self.game.target_x = LANE_POSITIONS[lane-1]-45
                        if event.key in (pygame.K_RIGHT, pygame.K_d):
                            center = self.game.player_x+45
                            lane = min(range(3), key=lambda i: abs(LANE_POSITIONS[i]-center))
                            if lane<2: self.game.target_x = LANE_POSITIONS[lane+1]-45
                        if event.key == pygame.K_ESCAPE:
                            self.state = "PAUSE"

            self.scroll_road()
            if self.state == "MENU": self.draw_menu()
            elif self.state == "SELECT": self.draw_select()
            elif self.state == "PLAY":
                if self.game.update(self.screen): self.state = "OVER"
                self.draw_text(f"Score: {self.game.score}", 30, (0,180,255), (SCREEN_WIDTH-220,20))
                self.draw_text(f"High: {self.game.highscore}", 30, (0,180,255), (SCREEN_WIDTH-220,60))
            elif self.state == "PAUSE": self.draw_pause()
            elif self.state == "OVER": self.draw_over()

            pygame.display.flip()

if __name__ == "__main__":
    GameApp().run()
