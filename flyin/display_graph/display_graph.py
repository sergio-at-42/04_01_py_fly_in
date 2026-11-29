from __future__ import annotations
import pygame # type: ignore
from pygame.locals import (  # type: ignore
    QUIT,
    KEYDOWN,
    K_ESCAPE,
    TEXTINPUT,
)
from flyin import RGBA
from flyin.zone import Zone, Color
from flyin.drone import Drone
from .sprite import SpDrone


class DisplayGraph():

    def __init__(self):
        pygame.init()
        self.running: bool = True
        self.resume: bool = False
        self.fps: int = 60
        # self.window: pygame.Surface
        # self.menu: pygame.Surface
        # self.main_area: pygame.Surface
        # self.resume_area: pygame.Surface
        # self.screen: pygame.Surface
        self.clock: pygame.time.ClockType

        self.bg_window_file: str = "flyin/display_graph/bg_window.jpg"
        self.bg_window = pygame.image.load(f"{self.bg_window_file}")

        self.window: pygame.Surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        pygame.display.set_caption("Fly-in")
        self.main_area: pygame.Surface = pygame.Surface(self.window.get_size(), pygame.SRCALPHA)
        
        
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

    def display_window(self) -> None:

        bg_center_x = int(
            (self.window.get_width() - self.bg_window.get_width()) / 2)

        self.clock = pygame.time.Clock()

        self.running = True
        self.resume = False

        drone_test = SpDrone()
        
        while self.running:
            # background display
            self.window.blit(self.bg_window, (bg_center_x, 0))

            # display zones
            self.display_zones()

            drone_test.anim()
            self.main_area.blit(drone_test.image, drone_test.rect)

            # poll for events
            self.events()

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

            self.clock.tick(60)

        pygame.quit()

    def display_zones(self) -> None:
        for z in Zone.hubs.values():
            x: int = z.xy[0] * 400 + 200
            y: int = z.xy[1] * 150 + x // 2
            c: RGBA = z.color.rgb()._replace(a = 128)
            pygame.draw.circle(self.main_area, c, (x, y), 64)

    @classmethod
    def display_drones_positions(cls) -> None:
        if len(Drone.fleet) < 1:
            print(">>>>>>   Fleet is empty   <<<<<<")
        else:
            for d in Drone.fleet:
                print(f"{d.id}-", end="")
                print(d.pos.color.ascii(), end="") # type: ignore
                print(f"{d.pos.name}", end="") # type: ignore
                print(Color.NONE.ascii(), end=" ")
            print()

    @classmethod
    def print_result(cls) -> None:
        from flyin.navigation import Navigation
        msg: str = f">>>   {Navigation.nb_turn}   <<<"
        spc: str = " " * ((80 - len(msg)) // 2)
        msg: str = spc + msg + spc
        # empty_line: str = "".ljust(len(msg))
        score: str = "SCORE   SCORE   SCORE   SCORE   SCORE   SCORE"
        best: str = "THIS IS THE BEST CODE I HAVE NEVER SEEN BEFORE"
        print(Color.NONE.ascii(), Color.BGCYAN.ascii(), Color.BLUE.ascii(), Color.DIMMED.ascii(), Color.BLINKING.ascii(), sep="", end="")
        print(score.rjust((len(msg) + len(score)) // 2).ljust(len(msg)))
        # print(empty_line)
        print(Color.NONE.ascii(), Color.BGBLUE.ascii(), Color.CYAN.ascii(), sep="", end="")
        # print(empty_line)
        print(msg)
        # print(empty_line)
        print(Color.NONE.ascii(), Color.BGCYAN.ascii(), Color.BLUE.ascii(), Color.DIMMED.ascii(), Color.BLINKING.ascii(), sep="", end="")
        # print(empty_line)
        print(best.rjust((len(msg) + len(best)) // 2).ljust(len(msg)))
        print(Color.NONE.ascii(), sep="", end="")
        print()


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
