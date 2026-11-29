import time
import pygame  # type: ignore


class Sprite(pygame.sprite.Sprite):  # type: ignore
    
    def __init__(self) -> None:
        # Call the parent class (Sprite) constructor
        pygame.sprite.Sprite.__init__(self)
        self.sprite_dir: str = "flyin/display_graph/sprite/"
        self.tardis: str = "tardis.png"
        self.image = pygame.image.load(
            f"{self.sprite_dir}{self.tardis}").convert_alpha()
        self.rect = self.image.get_rect()

    @classmethod
    def convert_pos(cls, grid_pos: tuple[int, int]) -> tuple[int, int]:
        grid_x: int = 0
        grid_y: int = 0
        grid_x, grid_y = grid_pos
        return ((grid_x * Maze.cell_size + 8, grid_y * Maze.cell_size + 8))


class SpDrone(Sprite):
    sp_img_1: str = "dalek_01.png"
    sp_img_2: str = "dalek_02.png"
    sp_img_3: str = "dalek_03.png"
    sp_img_4: str = "dalek_04.png"
    sp_img_5: str = "dalek_05.png"
    sp_img_6: str = "dalek_06.png"
    sp_img_7: str = "dalek_07.png"
    sp_img_8: str = "dalek_08.png"
    sp_img_9: str = "dalek_09.png"
    sp_img_10: str = "dalek_10.png"
    sp_img_11: str = "dalek_11.png"
    sp_img_12: str = "dalek_12.png"
    sp_img_13: str = "dalek_13.png"
    sp_img_14: str = "dalek_14.png"
    sp_img_15: str = "dalek_15.png"
    sp_img_16: str = "dalek_16.png"
    sp_img_17: str = "dalek_17.png"
    sp_img_18: str = "dalek_18.png"
    nb_img: int = 18

    def __init__(self) -> None:  # type: ignore
        super().__init__()
        self.num_img: int = 1
        self.prev_img: float = time.perf_counter()

    def anim(self) -> None:
        if (time.perf_counter() - self.prev_img) > 0.2:
            self.prev_img = time.perf_counter()
            self.num_img += 1
        if self.num_img > SpDrone.nb_img:
            self.num_img = 1
        self.image = pygame.image.load(f"{self.sprite_dir}{getattr(SpDrone, f"sp_img_{self.num_img}")}").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.x = 1000
        self.rect.y = 700
