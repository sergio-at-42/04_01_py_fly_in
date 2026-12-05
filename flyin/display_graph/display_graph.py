from __future__ import annotations
import time
from math import cos, pi, sin
import pygame # type: ignore
from pygame.locals import (  # type: ignore
    QUIT,
    KEYDOWN,
    K_ESCAPE,
    TEXTINPUT,
)
from flyin import RGBA
from flyin.zone import Zone, Color
from flyin.connection import Connection
from flyin.drone import Drone
from flyin.navigation import Navigation


class DisplayGraph():

    def __init__(self):
        pygame.init()
        self.running: bool = True
        self.resume: bool = False
        self.fps: int = 60
        self.between: int = 120
        self.num_between: int = 0
        self.clock: pygame.time.ClockType

        self.bg_window_file: str = "flyin/display_graph/bg_window.jpg"
        self.bg_window = pygame.image.load(f"{self.bg_window_file}")

        self.window: pygame.Surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        pygame.display.set_caption("Fly-in")
        self.main_area: pygame.Surface = pygame.Surface(self.window.get_size(), pygame.SRCALPHA)

        self.size_zone: int = 48
        self.decalage: int = self.size_zone + 16 + 16 * Drone.nb_drones if Drone.nb_drones <= 10 else 10

        xs: list[int] = [z.xy[0] for z in Zone.hubs.values()]
        self.min_x: int = min(xs)
        delta_x: int = max(xs) - self.min_x if max(xs) - self.min_x != 0 else 1
        self.ratio_x: int = (self.window.get_width() - (self.decalage * 2)) // delta_x

        ys: list[int] = [z.xy[1] for z in Zone.hubs.values()]
        self.min_y: int = min(ys)
        delta_y: int = max(ys) - self.min_y if max(ys) - self.min_y != 0 else 1
        self.ratio_y: int = ((self.window.get_height() // 2) - (self.decalage * 2)) // delta_y

        self.diagonale: int = (self.window.get_height() // 2) // delta_x

        for z in Zone.hubs.values():
            z.pixel.x = (z.xy[0] - self.min_x) * self.ratio_x + self.decalage
            z.pixel.y = (z.xy[1] - self.min_y) * self.ratio_y + self.diagonale * (z.xy[0] - self.min_x) + self.decalage

        # RESULT Area creation
        self.result_area = pygame.Surface((400, 160), pygame.SRCALPHA)
        self.result_area.fill(Color.ORANGE.rgb()._replace(a = 128))
            
        # RESUME Area creation
        self.resume_area = pygame.Surface((400, 160), pygame.SRCALPHA)
        self.resume_area.fill((0, 96, 0, 128))
        font = pygame.font.Font(None, 32)
        text = font.render("Press < ESC > to exit Fly-In", True,
                           (255, 128, 0))
        self.resume_area.blit(text, (
            (self.resume_area.get_width() - text.get_width()) // 2, 32))
        text = font.render("Press any other key to continue",
                           True, (255, 128, 0))
        self.resume_area.blit(text, (
            (self.resume_area.get_width() - text.get_width()) // 2, 96))

        Drone.reset()
        self.display_window()

    def display_window(self) -> None:

        bg_center_x = int(
            (self.window.get_width() - self.bg_window.get_width()) / 2)
        
        self.clock = pygame.time.Clock()

        self.running = True
        self.resume = False
        little_break: float = 0

        while self.running:
            # background display
            self.window.blit(self.bg_window, (bg_center_x, 0))
            self.main_area.fill((0, 0, 0, 0))

            # display connection
            self.display_connections()

            # display zones
            self.display_zones()

            # display drones
            self.display_drones()

            # move drones between positions
            if self.num_between >= self.between:
                self.num_between = 0
                little_break = time.perf_counter()
                Drone.fix_pos()
                if Zone.end_hub is not None and len(Zone.end_hub.drones) < Drone.nb_drones:
                    Navigation.next_turn()
            else:
                if little_break + 1 < time.perf_counter():
                    self.num_between += 1

            # poll for events
            self.events()

            # ########################################################################################
            # pygame.draw.line(self.main_area, (255, 128, 0),
            #                  (0, self.main_area.get_height() // 2),
            #                  (self.main_area.get_width(), self.main_area.get_height() // 2),
            #                  width=3)
            # ########################################################################################

            # Display the resume area
            if self.resume:
                self.main_area.blit(self.resume_area, ((
                    self.main_area.get_width() - self.resume_area.get_width()) // 2,
                    self.main_area.get_height() - 250))

            self.window.blit(self.main_area, (0, 0))
            pygame.display.flip()

            # waiting loop for resume
            if self.resume:
                self.resume_loop()

            self.clock.tick(self.fps)
            
            self.display_result()

        pygame.quit()

    def display_zones(self) -> None:
        for z in Zone.hubs.values():
            c: RGBA = z.color.rgb()._replace(a = 64)
            s: int = self.size_zone
            if z in [Zone.start_hub, Zone.end_hub]:
                s += 16 * (Drone.nb_drones if Drone.nb_drones <= 6 else 6)
            else:
                s += 16 * (z.max_drones if z.max_drones <= 6 else 6)
            pygame.draw.circle(self.main_area, c, (z.pixel.x, z.pixel.y), s)
            c = c._replace(a = 192)
            pygame.draw.circle(self.main_area, c, (z.pixel.x, z.pixel.y), s, width=16)
            c = c._replace(a = 255)
            pygame.draw.circle(self.main_area, c, (z.pixel.x, z.pixel.y), s, width=4)

            p: float = pi/2
            d: int = len(z.drones)
            for _ in range(z.max_drones):
                if d > 0:
                    c = c._replace(a = 255)
                    pygame.draw.circle(self.main_area, c, (z.pixel.x - cos(p) * s, z.pixel.y - sin(p) * s), 16)
                else:
                    c = c._replace(a = 128)
                    pygame.draw.circle(self.main_area, c, (z.pixel.x - cos(p) * s, z.pixel.y - sin(p) * s), 16)
                    c = c._replace(a = 255)
                    pygame.draw.circle(self.main_area, c, (z.pixel.x - cos(p) * s, z.pixel.y - sin(p) * s), 16, width=4)
                p += pi / 6
                d -= 1

            c = c._replace(a = 255)
            font = pygame.font.Font(None, s * 4 // len(z.name))
            text = font.render(z.name, True, c)
            self.main_area.blit(text, text.get_rect(center=(z.pixel.x, z.pixel.y)))
    

    def display_connections(self) -> None:
        for l in Connection.network.values():
            c: RGBA = l.zone1.color.rgb()._replace(a = 192)
            pygame.draw.line(self.main_area, c,
                             (l.zone1.pixel.x, l.zone1.pixel.y),
                             (l.zone2.pixel.x, l.zone2.pixel.y),
                             width=16)
            c: RGBA = l.zone1.color.rgb()._replace(a = 128)
            pygame.draw.line(self.main_area, c,
                             (l.zone1.pixel.x, l.zone1.pixel.y),
                             (l.zone2.pixel.x, l.zone2.pixel.y),
                             width=8)

    def display_drones(self) -> None:
        nb_d: int = 0
        for d in Drone.fleet:
            d.sprite.anim()
            self.convert_drone_pos(d)
            if self.between == 0:
                d.sprite.rect.x -= nb_d * 16
                d.sprite.rect.y -= nb_d * 16
                nb_d += 1
            # if d.pos in [Zone.start_hub, Zone.end_hub]:
                # d.sprite.rect.x -= nb_d * 16
                # d.sprite.rect.y -= nb_d * 16
                # nb_d += 1
            
            self.main_area.blit(d.sprite.image, d.sprite.rect)

    def convert_drone_pos(self, drone: Drone) -> None:
        x: int = int(((drone.pos.pixel.x - drone.prev_pos.pixel.x) / self.between) * self.num_between) + drone.prev_pos.pixel.x
        y: int = int(((drone.pos.pixel.y - drone.prev_pos.pixel.y) / self.between) * self.num_between) + drone.prev_pos.pixel.y
        drone.sprite.rect.x = x
        drone.sprite.rect.y = y

    def display_result(self) -> None:
        # from flyin.navigation import Navigation
        # msg: str = f">>>   {Navigation.nb_turn}   <<<"
        # spc: str = " " * ((80 - len(msg)) // 2)
        # msg: str = spc + msg + spc
        # # empty_line: str = "".ljust(len(msg))
        # score: str = "SCORE   SCORE   SCORE   SCORE   SCORE   SCORE"
        # best: str = "THIS IS THE BEST CODE I HAVE NEVER SEEN BEFORE"
        # print(Color.NONE.ascii(), Color.BGCYAN.ascii(), Color.BLUE.ascii(), Color.DIMMED.ascii(), Color.BLINKING.ascii(), sep="", end="")
        # print(score.rjust((len(msg) + len(score)) // 2).ljust(len(msg)))
        # # print(empty_line)
        # print(Color.NONE.ascii(), Color.BGBLUE.ascii(), Color.CYAN.ascii(), sep="", end="")
        # # print(empty_line)
        # print(msg)
        # # print(empty_line)
        # print(Color.NONE.ascii(), Color.BGCYAN.ascii(), Color.BLUE.ascii(), Color.DIMMED.ascii(), Color.BLINKING.ascii(), sep="", end="")
        # # print(empty_line)
        # print(best.rjust((len(msg) + len(best)) // 2).ljust(len(msg)))
        # print(Color.NONE.ascii(), sep="", end="")
        # print()

        # font = pygame.font.Font(None, 32)
        # text = font.render("Press < ESC > to exit Fly-In", True,
        #                     (255, 128, 0))
        # self.resume_area.blit(text, (
        #     (self.resume_area.get_width() - text.get_width()) // 2, 32))
        # text = font.render("Press any other key to continue",
        #                     True, (255, 128, 0))
        # self.resume_area.blit(text, (
        #     (self.resume_area.get_width() - text.get_width()) // 2, 96))

        # Color.ORANGE.rgb()._replace(a = 64)
        # font = pygame.font.Font(None, s * 4 // len(z.name))
        # text = font.render(z.name, True, c)
        # self.main_area.blit(text, text.get_rect(center=(z.pixel.x, z.pixel.y)))

        self.main_area.blit(self.result_area, ((16 , self.main_area.get_height() - 250)))

    def events(self) -> None:
            # poll for events
            # pygame.QUIT event means the user clicked X to close your window
            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False
                elif event.type == KEYDOWN:
                    # If any key is down stop the loop.
                    self.resume = True

    def resume_loop(self) -> None:
        key_down: bool = False
        self.resume = False
        while not key_down:
            for event in pygame.event.get():
                if event.type == QUIT:
                    key_down = True
                    self.running = False
                elif event.type == KEYDOWN:
                    key_down = True
                    if getattr(event, "key", None) == K_ESCAPE:
                        self.running = False

    def waiting_loop(self) -> None:
        key_down: bool = False
        while not key_down:
            for event in pygame.event.get():
                if event.type == QUIT:
                    key_down = True
                    self.running = False
                elif event.type == KEYDOWN:
                    key_down = True
