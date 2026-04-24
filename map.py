import pygame
from config import *
import random
import math


def draw_soft_circle(screen, color, center, radius, alpha=255):
    surf = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
    soft_color = color + (alpha,) if len(color) == 3 else color
    for r in range(radius, 0, -1):
        factor = r / radius
        inner_color = (
            int(soft_color[0] * factor + 255 * (1 - factor) * 0.3),
            int(soft_color[1] * factor + 255 * (1 - factor) * 0.3),
            int(soft_color[2] * factor + 255 * (1 - factor) * 0.3),
            soft_color[3] if len(soft_color) == 4 else 255
        )
        pygame.draw.circle(surf, inner_color, (radius + 2, radius + 2), r)
    screen.blit(surf, (center[0] - radius - 2, center[1] - radius - 2))


def draw_soft_ellipse(screen, color, rect, alpha=255):
    surf = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    soft_color = color + (alpha,) if len(color) == 3 else color
    center_x = rect[2] // 2
    center_y = rect[3] // 2
    rx = rect[2] // 2
    ry = rect[3] // 2
    
    for r in range(min(rx, ry), 0, -1):
        factor = r / min(rx, ry)
        inner_color = (
            int(soft_color[0] * factor + 255 * (1 - factor) * 0.2),
            int(soft_color[1] * factor + 255 * (1 - factor) * 0.2),
            int(soft_color[2] * factor + 255 * (1 - factor) * 0.2),
            soft_color[3] if len(soft_color) == 4 else 255
        )
        rx_inner = int(rx * factor)
        ry_inner = int(ry * factor)
        pygame.draw.ellipse(surf, inner_color, (center_x - rx_inner, center_y - ry_inner, rx_inner * 2, ry_inner * 2))
    screen.blit(surf, (rect[0], rect[1]))


def lerp_color(color1, color2, t):
    return (
        int(color1[0] + (color2[0] - color1[0]) * t),
        int(color1[1] + (color2[1] - color1[1]) * t),
        int(color1[2] + (color2[2] - color1[2]) * t)
    )


class GameMap:
    def __init__(self):
        self.path = 0
        self.grid = []
        self.path_points = []
        self.path_grid = set()
        self.decorations = []
        self.streams = []
        self.grass_variation = {}
        self.current_level = 1
        self.load_map(1)
    
    def load_map(self, level):
        self.current_level = level
        self.grid = [[0 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        self.decorations = []
        self.streams = []
        
        if level == 1:
            self.create_path_level_1()
        elif level == 2:
            self.create_path_level_2()
        elif level == 3:
            self.create_path_level_3()
        elif level == 4:
            self.create_path_level_4()
        elif level == 5:
            self.create_path_level_5()
        elif level == 6:
            self.create_path_level_6()
        elif level == 7:
            self.create_path_level_7()
        elif level == 8:
            self.create_path_level_8()
        elif level == 9:
            self.create_path_level_9()
        elif level == 10:
            self.create_path_level_10()
        elif level == 11:
            self.create_path_level_11()
        elif level == 12:
            self.create_path_level_12()
        elif level == 13:
            self.create_path_level_13()
        elif level == 14:
            self.create_path_level_14()
        elif level == 15:
            self.create_path_level_15()
        elif level == 16:
            self.create_path_level_16()
        elif level == 17:
            self.create_path_level_17()
        elif level == 18:
            self.create_path_level_18()
        elif level == 19:
            self.create_path_level_19()
        elif level == 20:
            self.create_path_level_20()
        elif level == 21:
            self.create_path_level_21()
        elif level == 22:
            self.create_path_level_22()
        elif level == 23:
            self.create_path_level_23()
        elif level == 24:
            self.create_path_level_24()
        elif level == 25:
            self.create_path_level_25()
        elif level == 26:
            self.create_path_level_26()
        elif level == 27:
            self.create_path_level_27()
        elif level == 28:
            self.create_path_level_28()
        elif level == 29:
            self.create_path_level_29()
        elif level == 30:
            self.create_path_level_30()
        else:
            self.create_path_level_1()
        
        self.generate_decorations()
        self.generate_streams()
    
    def add_path_cell(self, x, y):
        if 0 <= x < GRID_COLS and 0 <= y < GRID_ROWS:
            self.grid[y][x] = 1
            self.path_grid.add((x, y))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2))
    
    def add_horizontal_path(self, start_x, end_x, y):
        step = 1 if start_x <= end_x else -1
        for x in range(start_x, end_x + step, step):
            self.add_path_cell(x, y)
    
    def add_vertical_path(self, start_y, end_y, x):
        step = 1 if start_y <= end_y else -1
        for y in range(start_y, end_y + step, step):
            self.add_path_cell(x, y)
    
    def create_path_level_1(self):
        self.path_points = []
        self.path_grid = set()
        
        path_y = 5
        self.add_horizontal_path(0, GRID_COLS // 4, path_y)
        self.add_vertical_path(path_y + 1, GRID_ROWS - 3, GRID_COLS // 4)
        self.add_horizontal_path(GRID_COLS // 4 + 1, 3 * GRID_COLS // 4, GRID_ROWS - 3)
        self.add_vertical_path(GRID_ROWS - 4, 2, 3 * GRID_COLS // 4)
        self.add_horizontal_path(3 * GRID_COLS // 4 + 1, GRID_COLS - 1, 2)
    
    def create_path_level_2(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS // 2, 2)
        self.add_vertical_path(3, GRID_ROWS - 3, GRID_COLS // 2)
        self.add_horizontal_path(GRID_COLS // 2 + 1, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_3(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS // 3, 2)
        self.add_vertical_path(3, GRID_ROWS // 2, GRID_COLS // 3)
        self.add_horizontal_path(GRID_COLS // 3 + 1, 2 * GRID_COLS // 3, GRID_ROWS // 2)
        self.add_vertical_path(GRID_ROWS // 2 + 1, GRID_ROWS - 4, 2 * GRID_COLS // 3)
        self.add_horizontal_path(2 * GRID_COLS // 3 + 1, GRID_COLS - 1, GRID_ROWS - 4)
    
    def create_path_level_4(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_vertical_path(0, GRID_ROWS - 1, 2)
        self.add_horizontal_path(3, GRID_COLS - 3, GRID_ROWS - 1)
        self.add_vertical_path(GRID_ROWS - 2, 0, GRID_COLS - 3)
        self.add_horizontal_path(GRID_COLS - 4, 2, 0)
        self.add_vertical_path(1, GRID_ROWS // 2, 2)
        self.add_horizontal_path(3, GRID_COLS - 1, GRID_ROWS // 2)
    
    def create_path_level_5(self):
        self.path_points = []
        self.path_grid = set()
        
        mid_x = GRID_COLS // 2
        mid_y = GRID_ROWS // 2
        
        self.add_horizontal_path(0, mid_x - 1, GRID_ROWS - 2)
        self.add_vertical_path(GRID_ROWS - 3, 2, mid_x - 1)
        self.add_horizontal_path(mid_x, GRID_COLS - 2, 2)
        self.add_vertical_path(3, mid_y, GRID_COLS - 2)
        self.add_horizontal_path(GRID_COLS - 3, mid_x, mid_y)
        self.add_vertical_path(mid_y + 1, GRID_ROWS - 3, mid_x)
        self.add_horizontal_path(mid_x + 1, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_6(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS // 5, 3)
        self.add_vertical_path(4, GRID_ROWS - 4, GRID_COLS // 5)
        self.add_horizontal_path(GRID_COLS // 5 + 1, 2 * GRID_COLS // 5, GRID_ROWS - 4)
        self.add_vertical_path(GRID_ROWS - 5, 3, 2 * GRID_COLS // 5)
        self.add_horizontal_path(2 * GRID_COLS // 5 + 1, 3 * GRID_COLS // 5, 3)
        self.add_vertical_path(4, GRID_ROWS - 4, 3 * GRID_COLS // 5)
        self.add_horizontal_path(3 * GRID_COLS // 5 + 1, 4 * GRID_COLS // 5, GRID_ROWS - 4)
        self.add_vertical_path(GRID_ROWS - 5, 3, 4 * GRID_COLS // 5)
        self.add_horizontal_path(4 * GRID_COLS // 5 + 1, GRID_COLS - 1, 3)
    
    def create_path_level_7(self):
        self.path_points = []
        self.path_grid = set()
        
        center_y = GRID_ROWS // 2
        self.add_horizontal_path(0, GRID_COLS - 1, center_y)
        
        for i in range(1, 5):
            x = i * (GRID_COLS // 5)
            if i % 2 == 1:
                self.add_vertical_path(center_y - 1, max(1, center_y - 3), x)
                self.add_vertical_path(center_y + 1, min(GRID_ROWS - 2, center_y + 3), x)
            else:
                self.add_vertical_path(center_y + 1, min(GRID_ROWS - 2, center_y + 3), x)
                self.add_vertical_path(center_y - 1, max(1, center_y - 3), x)
    
    def create_path_level_8(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_vertical_path(0, GRID_ROWS // 2, 1)
        self.add_horizontal_path(2, GRID_COLS // 3, GRID_ROWS // 2)
        self.add_vertical_path(GRID_ROWS // 2 - 1, 1, GRID_COLS // 3)
        self.add_horizontal_path(GRID_COLS // 3 + 1, 2 * GRID_COLS // 3, 1)
        self.add_vertical_path(2, GRID_ROWS - 2, 2 * GRID_COLS // 3)
        self.add_horizontal_path(2 * GRID_COLS // 3 + 1, GRID_COLS - 2, GRID_ROWS - 2)
        self.add_vertical_path(GRID_ROWS - 3, GRID_ROWS // 2, GRID_COLS - 2)
        self.add_horizontal_path(GRID_COLS - 3, GRID_COLS // 2, GRID_ROWS // 2)
        self.add_vertical_path(GRID_ROWS // 2 + 1, GRID_ROWS - 3, GRID_COLS // 2)
        self.add_horizontal_path(GRID_COLS // 2 + 1, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_9(self):
        self.path_points = []
        self.path_grid = set()
        
        for i in range(5):
            y = i * 3 + 1
            if i % 2 == 0:
                self.add_horizontal_path(1, GRID_COLS - 2, y)
                if i < 4:
                    self.add_vertical_path(y + 1, y + 3, GRID_COLS - 2)
            else:
                self.add_horizontal_path(GRID_COLS - 2, 1, y)
                if i < 4:
                    self.add_vertical_path(y + 1, y + 3, 1)
        
        self.add_horizontal_path(1, GRID_COLS - 1, GRID_ROWS - 2)
    
    def create_path_level_10(self):
        self.path_points = []
        self.path_grid = set()
        
        center_x = GRID_COLS // 2
        center_y = GRID_ROWS // 2
        
        self.add_horizontal_path(0, center_x - 2, 1)
        self.add_vertical_path(2, center_y - 2, center_x - 2)
        self.add_horizontal_path(center_x - 1, center_x + 1, center_y - 2)
        self.add_vertical_path(center_y - 1, center_y + 1, center_x + 1)
        self.add_horizontal_path(center_x, center_x - 1, center_y + 1)
        self.add_vertical_path(center_y, 1, center_x - 1)
        self.add_horizontal_path(center_x, GRID_COLS - 3, 1)
        self.add_vertical_path(2, center_y + 2, GRID_COLS - 3)
        self.add_horizontal_path(GRID_COLS - 4, center_x + 2, center_y + 2)
        self.add_vertical_path(center_y + 3, GRID_ROWS - 3, center_x + 2)
        self.add_horizontal_path(center_x + 1, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_11(self):
        self.path_points = []
        self.path_grid = set()
        
        mid_x = GRID_COLS // 2
        self.add_horizontal_path(0, mid_x, 2)
        self.add_vertical_path(3, GRID_ROWS - 4, mid_x)
        self.add_horizontal_path(mid_x + 1, GRID_COLS - 1, GRID_ROWS - 4)
    
    def create_path_level_12(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS - 3, 1)
        self.add_vertical_path(2, GRID_ROWS // 2, GRID_COLS - 3)
        self.add_horizontal_path(GRID_COLS - 4, 2, GRID_ROWS // 2)
        self.add_vertical_path(GRID_ROWS // 2 + 1, GRID_ROWS - 3, 2)
        self.add_horizontal_path(3, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_13(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_vertical_path(0, GRID_ROWS - 2, 1)
        self.add_horizontal_path(2, GRID_COLS // 2, GRID_ROWS - 2)
        self.add_vertical_path(GRID_ROWS - 3, 2, GRID_COLS // 2)
        self.add_horizontal_path(GRID_COLS // 2 + 1, GRID_COLS - 2, 2)
        self.add_vertical_path(3, GRID_ROWS - 2, GRID_COLS - 2)
        self.add_horizontal_path(GRID_COLS - 3, GRID_COLS - 1, GRID_ROWS - 2)
    
    def create_path_level_14(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS // 4, 3)
        self.add_vertical_path(4, GRID_ROWS - 5, GRID_COLS // 4)
        self.add_horizontal_path(GRID_COLS // 4 + 1, 3 * GRID_COLS // 4, GRID_ROWS - 5)
        self.add_vertical_path(GRID_ROWS - 6, 3, 3 * GRID_COLS // 4)
        self.add_horizontal_path(3 * GRID_COLS // 4 + 1, GRID_COLS - 1, 3)
    
    def create_path_level_15(self):
        self.path_points = []
        self.path_grid = set()
        
        center_y = GRID_ROWS // 2
        self.add_horizontal_path(0, GRID_COLS - 1, center_y)
        
        for i in range(1, 6):
            x = i * (GRID_COLS // 6)
            if i % 2 == 1:
                self.add_vertical_path(center_y - 1, max(1, center_y - 4), x)
            else:
                self.add_vertical_path(center_y + 1, min(GRID_ROWS - 2, center_y + 4), x)
    
    def create_path_level_16(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS // 3, 1)
        self.add_vertical_path(2, GRID_ROWS - 3, GRID_COLS // 3)
        self.add_horizontal_path(GRID_COLS // 3 + 1, 2 * GRID_COLS // 3, GRID_ROWS - 3)
        self.add_vertical_path(GRID_ROWS - 4, 1, 2 * GRID_COLS // 3)
        self.add_horizontal_path(2 * GRID_COLS // 3 + 1, GRID_COLS - 1, 1)
    
    def create_path_level_17(self):
        self.path_points = []
        self.path_grid = set()
        
        mid_x = GRID_COLS // 2
        mid_y = GRID_ROWS // 2
        
        self.add_vertical_path(0, mid_y, 2)
        self.add_horizontal_path(3, mid_x - 1, mid_y)
        self.add_vertical_path(mid_y - 1, 1, mid_x - 1)
        self.add_horizontal_path(mid_x, mid_x + 1, 1)
        self.add_vertical_path(2, mid_y, mid_x + 1)
        self.add_horizontal_path(mid_x + 2, GRID_COLS - 3, mid_y)
        self.add_vertical_path(mid_y + 1, GRID_ROWS - 3, GRID_COLS - 3)
        self.add_horizontal_path(GRID_COLS - 4, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_18(self):
        self.path_points = []
        self.path_grid = set()
        
        for i in range(4):
            y = i * 4 + 1
            if i % 2 == 0:
                self.add_horizontal_path(1, GRID_COLS - 2, y)
                if i < 3:
                    self.add_vertical_path(y + 1, y + 4, GRID_COLS - 2)
            else:
                self.add_horizontal_path(GRID_COLS - 2, 1, y)
                if i < 3:
                    self.add_vertical_path(y + 1, y + 4, 1)
        
        self.add_horizontal_path(1, GRID_COLS - 1, GRID_ROWS - 2)
    
    def create_path_level_19(self):
        self.path_points = []
        self.path_grid = set()
        
        center_x = GRID_COLS // 2
        center_y = GRID_ROWS // 2
        
        self.add_horizontal_path(0, center_x - 3, 2)
        self.add_vertical_path(3, center_y - 2, center_x - 3)
        self.add_horizontal_path(center_x - 2, center_x + 2, center_y - 2)
        self.add_vertical_path(center_y - 1, center_y + 2, center_x + 2)
        self.add_horizontal_path(center_x + 1, center_x - 2, center_y + 2)
        self.add_vertical_path(center_y + 1, GRID_ROWS - 4, center_x - 2)
        self.add_horizontal_path(center_x - 1, GRID_COLS - 1, GRID_ROWS - 4)
    
    def create_path_level_20(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS - 1, 2)
        self.add_vertical_path(3, GRID_ROWS - 5, GRID_COLS - 1)
        self.add_horizontal_path(GRID_COLS - 2, 2, GRID_ROWS - 5)
        self.add_vertical_path(GRID_ROWS - 6, 3, 2)
        self.add_horizontal_path(3, GRID_COLS - 3, 3)
        self.add_vertical_path(4, GRID_ROWS - 3, GRID_COLS - 3)
        self.add_horizontal_path(GRID_COLS - 4, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_21(self):
        self.path_points = []
        self.path_grid = set()
        
        mid_x = GRID_COLS // 2
        self.add_horizontal_path(0, mid_x - 2, 3)
        self.add_vertical_path(4, GRID_ROWS // 2, mid_x - 2)
        self.add_horizontal_path(mid_x - 1, mid_x + 1, GRID_ROWS // 2)
        self.add_vertical_path(GRID_ROWS // 2 + 1, GRID_ROWS - 4, mid_x + 1)
        self.add_horizontal_path(mid_x + 2, GRID_COLS - 1, GRID_ROWS - 4)
    
    def create_path_level_22(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_vertical_path(0, GRID_ROWS // 3, 1)
        self.add_horizontal_path(2, GRID_COLS - 2, GRID_ROWS // 3)
        self.add_vertical_path(GRID_ROWS // 3 + 1, 2 * GRID_ROWS // 3, GRID_COLS - 2)
        self.add_horizontal_path(GRID_COLS - 3, 2, 2 * GRID_ROWS // 3)
        self.add_vertical_path(2 * GRID_ROWS // 3 + 1, GRID_ROWS - 2, 2)
        self.add_horizontal_path(3, GRID_COLS - 1, GRID_ROWS - 2)
    
    def create_path_level_23(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS // 5, 2)
        self.add_vertical_path(3, GRID_ROWS - 3, GRID_COLS // 5)
        self.add_horizontal_path(GRID_COLS // 5 + 1, 2 * GRID_COLS // 5, GRID_ROWS - 3)
        self.add_vertical_path(GRID_ROWS - 4, 2, 2 * GRID_COLS // 5)
        self.add_horizontal_path(2 * GRID_COLS // 5 + 1, 3 * GRID_COLS // 5, 2)
        self.add_vertical_path(3, GRID_ROWS - 3, 3 * GRID_COLS // 5)
        self.add_horizontal_path(3 * GRID_COLS // 5 + 1, 4 * GRID_COLS // 5, GRID_ROWS - 3)
        self.add_vertical_path(GRID_ROWS - 4, 2, 4 * GRID_COLS // 5)
        self.add_horizontal_path(4 * GRID_COLS // 5 + 1, GRID_COLS - 1, 2)
    
    def create_path_level_24(self):
        self.path_points = []
        self.path_grid = set()
        
        center_y = GRID_ROWS // 2
        self.add_horizontal_path(0, GRID_COLS - 1, center_y)
        
        for i in range(1, 8):
            x = i * (GRID_COLS // 8)
            if i % 2 == 1:
                self.add_vertical_path(center_y - 1, max(1, center_y - 2), x)
            else:
                self.add_vertical_path(center_y + 1, min(GRID_ROWS - 2, center_y + 2), x)
    
    def create_path_level_25(self):
        self.path_points = []
        self.path_grid = set()
        
        center_x = GRID_COLS // 2
        center_y = GRID_ROWS // 2
        
        self.add_horizontal_path(0, center_x, 1)
        self.add_vertical_path(2, center_y, center_x)
        self.add_horizontal_path(center_x - 1, center_x + 1, center_y)
        self.add_vertical_path(center_y + 1, GRID_ROWS - 3, center_x)
        self.add_horizontal_path(center_x + 1, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_26(self):
        self.path_points = []
        self.path_grid = set()
        
        for i in range(6):
            y = i * 2 + 1
            if i % 2 == 0:
                self.add_horizontal_path(1, GRID_COLS - 2, y)
                if i < 5:
                    self.add_vertical_path(y + 1, y + 2, GRID_COLS - 2)
            else:
                self.add_horizontal_path(GRID_COLS - 2, 1, y)
                if i < 5:
                    self.add_vertical_path(y + 1, y + 2, 1)
        
        self.add_horizontal_path(1, GRID_COLS - 1, GRID_ROWS - 2)
    
    def create_path_level_27(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS - 4, 2)
        self.add_vertical_path(3, GRID_ROWS // 2, GRID_COLS - 4)
        self.add_horizontal_path(GRID_COLS - 5, 3, GRID_ROWS // 2)
        self.add_vertical_path(GRID_ROWS // 2 + 1, GRID_ROWS - 4, 3)
        self.add_horizontal_path(4, GRID_COLS - 2, GRID_ROWS - 4)
        self.add_vertical_path(GRID_ROWS - 5, 2, GRID_COLS - 2)
        self.add_horizontal_path(GRID_COLS - 3, GRID_COLS - 1, 2)
    
    def create_path_level_28(self):
        self.path_points = []
        self.path_grid = set()
        
        mid_x = GRID_COLS // 2
        mid_y = GRID_ROWS // 2
        
        self.add_vertical_path(0, mid_y - 2, 1)
        self.add_horizontal_path(2, mid_x - 1, mid_y - 2)
        self.add_vertical_path(mid_y - 1, mid_y + 1, mid_x - 1)
        self.add_horizontal_path(mid_x, mid_x + 1, mid_y + 1)
        self.add_vertical_path(mid_y, mid_y - 2, mid_x + 1)
        self.add_horizontal_path(mid_x + 2, GRID_COLS - 3, mid_y - 2)
        self.add_vertical_path(mid_y - 1, GRID_ROWS - 3, GRID_COLS - 3)
        self.add_horizontal_path(GRID_COLS - 4, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_29(self):
        self.path_points = []
        self.path_grid = set()
        
        self.add_horizontal_path(0, GRID_COLS // 4, 1)
        self.add_vertical_path(2, GRID_ROWS // 2, GRID_COLS // 4)
        self.add_horizontal_path(GRID_COLS // 4 + 1, 2 * GRID_COLS // 4, GRID_ROWS // 2)
        self.add_vertical_path(GRID_ROWS // 2 + 1, 1, 2 * GRID_COLS // 4)
        self.add_horizontal_path(2 * GRID_COLS // 4 + 1, 3 * GRID_COLS // 4, 1)
        self.add_vertical_path(2, GRID_ROWS - 3, 3 * GRID_COLS // 4)
        self.add_horizontal_path(3 * GRID_COLS // 4 + 1, GRID_COLS - 1, GRID_ROWS - 3)
    
    def create_path_level_30(self):
        self.path_points = []
        self.path_grid = set()
        
        center_x = GRID_COLS // 2
        center_y = GRID_ROWS // 2
        
        self.add_horizontal_path(0, center_x - 3, 2)
        self.add_vertical_path(3, center_y - 3, center_x - 3)
        self.add_horizontal_path(center_x - 2, center_x + 2, center_y - 3)
        self.add_vertical_path(center_y - 2, center_y + 2, center_x + 2)
        self.add_horizontal_path(center_x + 1, center_x - 2, center_y + 2)
        self.add_vertical_path(center_y + 1, center_y - 3, center_x - 2)
        self.add_horizontal_path(center_x - 1, center_x + 1, center_y - 3)
        self.add_vertical_path(center_y - 2, GRID_ROWS - 4, center_x + 1)
        self.add_horizontal_path(center_x + 2, GRID_COLS - 1, GRID_ROWS - 4)
    
    def is_stream_cell(self, grid_x, grid_y):
        for stream in self.streams:
            if (grid_x, grid_y) in stream["cells"]:
                return True
        return False
    
    def can_place_tower(self, grid_x, grid_y):
        if grid_x < 0 or grid_x >= GRID_COLS or grid_y < 0 or grid_y >= GRID_ROWS:
            return False
        if (grid_x, grid_y) in self.path_grid:
            return False
        if self.grid[grid_y][grid_x] != 0:
            return False
        if self.is_decoration(grid_x, grid_y):
            return False
        if self.is_stream_cell(grid_x, grid_y):
            return False
        return True
    
    def is_decoration(self, grid_x, grid_y):
        for dec in self.decorations:
            if dec["grid_x"] == grid_x and dec["grid_y"] == grid_y:
                return True
        return False
    
    def get_decoration_at(self, grid_x, grid_y):
        for dec in self.decorations:
            if dec["grid_x"] == grid_x and dec["grid_y"] == grid_y:
                return dec
        return None
    
    def attack_decoration(self, grid_x, grid_y, damage=10):
        dec = self.get_decoration_at(grid_x, grid_y)
        if dec and dec.get("attackable", False) and dec.get("health", 0) > 0:
            dec["health"] -= damage
            if dec["health"] <= 0:
                dec["health"] = 0
                dec["destroyed"] = True
                return dec.get("gold_reward", 0)
            return 0
        return 0
    
    def generate_decorations(self):
        random.seed(self.current_level * 100)
        self.decorations = []
        
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                if (x, y) not in self.path_grid:
                    if random.random() < 0.10:
                        dec_type = random.choice(["tree", "bush", "rock", "flower"])
                        config = DECORATION_CONFIG.get(dec_type, {})
                        health = config.get("health", 0)
                        max_health = health
                        gold_reward = config.get("gold_reward", 0)
                        attackable = config.get("attackable", False)
                        
                        self.decorations.append({
                            "grid_x": x,
                            "grid_y": y,
                            "type": dec_type,
                            "size": random.randint(20, 35),
                            "variation": random.randint(0, 2),
                            "health": health,
                            "max_health": max_health,
                            "gold_reward": gold_reward,
                            "attackable": attackable,
                            "destroyed": False
                        })
    
    def generate_streams(self):
        random.seed(self.current_level * 50)
        self.streams = []
        
        stream_count = random.randint(1, 3)
        for _ in range(stream_count):
            start_x = random.randint(0, GRID_COLS - 1)
            start_y = random.randint(0, GRID_ROWS - 1)
            
            while (start_x, start_y) in self.path_grid:
                start_x = random.randint(0, GRID_COLS - 1)
                start_y = random.randint(0, GRID_ROWS - 1)
            
            stream_length = random.randint(3, 6)
            stream_cells = []
            current_x, current_y = start_x, start_y
            direction = random.choice(["horizontal", "vertical", "diagonal"])
            
            for _ in range(stream_length):
                if 0 <= current_x < GRID_COLS and 0 <= current_y < GRID_ROWS:
                    if (current_x, current_y) not in self.path_grid:
                        stream_cells.append((current_x, current_y))
                
                if direction == "horizontal":
                    current_x += 1
                elif direction == "vertical":
                    current_y += 1
                else:
                    current_x += 1
                    current_y += 1
            
            if stream_cells:
                self.streams.append({
                    "cells": stream_cells,
                    "width": random.randint(25, 35)
                })
    
    def draw_tree(self, screen, x, y, size, variation, dec=None):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        trunk_width = max(size // 5, 4)
        trunk_height = max(size // 2, 12)
        trunk_x = cx - trunk_width // 2
        trunk_y = cy - trunk_height // 4
        
        shadow_offset = 3
        pygame.draw.rect(screen, (40, 20, 10), 
                        (trunk_x + shadow_offset, trunk_y + shadow_offset, 
                         trunk_width, trunk_height), border_radius=2)
        
        pygame.draw.rect(screen, TREE_TRUNK_BROWN, 
                        (trunk_x, trunk_y, trunk_width, trunk_height), border_radius=2)
        
        trunk_highlight = (160, 110, 70)
        pygame.draw.rect(screen, trunk_highlight, 
                        (trunk_x + 1, trunk_y + 1, trunk_width // 3, trunk_height - 2), border_radius=1)
        
        trunk_shadow = (80, 50, 20)
        pygame.draw.rect(screen, trunk_shadow, 
                        (trunk_x + trunk_width - 2, trunk_y + 2, 1, trunk_height - 4))
        
        canopy_radius = max(size // 2, 10)
        canopy_y = cy - trunk_height // 2 - 8
        
        canopy_shadow_surf = pygame.Surface((canopy_radius * 2 + 10, canopy_radius * 2 + 10), pygame.SRCALPHA)
        pygame.draw.circle(canopy_shadow_surf, (0, 0, 0, 60), 
                         (canopy_radius + 5, canopy_radius + 8), canopy_radius)
        screen.blit(canopy_shadow_surf, (cx - canopy_radius - 5 + shadow_offset, canopy_y - canopy_radius - 5 + shadow_offset))
        
        canopy_layers = 3
        for layer in range(canopy_layers, 0, -1):
            layer_radius = int(canopy_radius * (1.0 - (canopy_layers - layer) * 0.2))
            layer_y = canopy_y - (canopy_layers - layer) * 3
            
            if layer == canopy_layers:
                color = TREE_CANOPY_GREEN_DARK
            elif layer == canopy_layers - 1:
                color = TREE_CANOPY_GREEN
            else:
                color = TREE_CANOPY_GREEN_LIGHT
            
            draw_soft_circle(screen, color, (cx, layer_y), layer_radius)
        
        highlight_surf = pygame.Surface((canopy_radius, canopy_radius // 2), pygame.SRCALPHA)
        pygame.draw.ellipse(highlight_surf, (150, 220, 150, 80), 
                          (0, 0, canopy_radius - 2, canopy_radius // 2 - 2))
        screen.blit(highlight_surf, (cx - canopy_radius // 2 - 2, canopy_y - canopy_radius + 4))
    
    def draw_bush(self, screen, x, y, size, variation, dec=None):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        colors = [BUSH_GREEN, BUSH_GREEN_LIGHT, BUSH_GREEN_DARK]
        base_color = colors[variation]
        radius = max(size // 2, 7)
        
        shadow_offset = 2
        shadow_surf = pygame.Surface((radius * 2 + 8, radius * 2 + 8), pygame.SRCALPHA)
        pygame.draw.circle(shadow_surf, (0, 0, 0, 50), 
                         (radius + 4, radius + 5), radius)
        screen.blit(shadow_surf, (cx - radius - 4 + shadow_offset, cy - radius - 4 + shadow_offset))
        
        bush_layers = 4
        for layer in range(bush_layers, 0, -1):
            layer_radius = int(radius * (1.0 - (bush_layers - layer) * 0.15))
            layer_y = cy - (bush_layers - layer) * 2
            
            factor = 0.8 + (bush_layers - layer) * 0.1
            layer_color = (
                min(int(base_color[0] * factor), 255),
                min(int(base_color[1] * factor), 255),
                min(int(base_color[2] * factor), 255)
            )
            
            draw_soft_circle(screen, layer_color, (cx, layer_y), layer_radius)
        
        highlight_surf = pygame.Surface((radius, radius // 2), pygame.SRCALPHA)
        highlight_color = (
            min(int(base_color[0] * 1.3), 255),
            min(int(base_color[1] * 1.3), 255),
            min(int(base_color[2] * 1.3), 255)
        )
        pygame.draw.ellipse(highlight_surf, highlight_color + (60,), 
                          (0, 0, radius - 2, radius // 2 - 2))
        screen.blit(highlight_surf, (cx - radius // 2 - 1, cy - radius + 3))
    
    def draw_rock(self, screen, x, y, size, variation, dec=None):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        ellipse_w = size
        ellipse_h = int(size // 1.5)
        
        shadow_offset = 2
        shadow_surf = pygame.Surface((ellipse_w + 8, ellipse_h + 8), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 60), 
                          (4, 5, ellipse_w, ellipse_h))
        screen.blit(shadow_surf, (cx - ellipse_w // 2 - 4 + shadow_offset, 
                                   cy - ellipse_h // 2 - 4 + shadow_offset))
        
        rock_layers = 3
        for layer in range(rock_layers, 0, -1):
            layer_w = int(ellipse_w * (1.0 - (rock_layers - layer) * 0.15))
            layer_h = int(ellipse_h * (1.0 - (rock_layers - layer) * 0.1))
            layer_y = cy - (rock_layers - layer) * 2
            
            if layer == rock_layers:
                color = ROCK_GRAY_DARK
            elif layer == rock_layers - 1:
                color = ROCK_GRAY
            else:
                color = ROCK_GRAY_LIGHT
            
            pygame.draw.ellipse(screen, color, 
                              (cx - layer_w // 2, cy - layer_h // 2, layer_w, layer_h))
        
        highlight_surf = pygame.Surface((ellipse_w // 2, ellipse_h // 2), pygame.SRCALPHA)
        pygame.draw.ellipse(highlight_surf, (180, 180, 190, 80), 
                          (0, 0, ellipse_w // 2 - 2, ellipse_h // 2 - 2))
        screen.blit(highlight_surf, (cx - ellipse_w // 2 + 2, cy - ellipse_h // 2 + 2))
    
    def draw_flower(self, screen, x, y, size, variation, dec=None):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        colors = [(255, 182, 193), (255, 255, 150), (255, 105, 180), (180, 150, 255)]
        petal_color = colors[variation % len(colors)]
        center_color = (255, 220, 100)
        petal_radius = max(size // 4, 4)
        
        stem_shadow_surf = pygame.Surface((6, GRID_SIZE), pygame.SRCALPHA)
        pygame.draw.line(stem_shadow_surf, (0, 0, 0, 40), (3, 0), (3, GRID_SIZE), 3)
        screen.blit(stem_shadow_surf, (cx - 3 + 2, cy - 5 + 2))
        
        pygame.draw.line(screen, (50, 160, 50), (cx, cy - 5), 
                        (cx, cy + GRID_SIZE // 2 - 2), 3)
        pygame.draw.line(screen, (80, 190, 80), (cx - 1, cy - 5), 
                        (cx - 1, cy + GRID_SIZE // 2 - 2), 1)
        
        leaf_points = [
            (cx, cy + 8),
            (cx + 8, cy + 16),
            (cx, cy + 12)
        ]
        leaf_shadow_points = [
            (cx + 1, cy + 9),
            (cx + 9, cy + 17),
            (cx + 1, cy + 13)
        ]
        pygame.draw.polygon(screen, (30, 100, 30), leaf_shadow_points)
        pygame.draw.polygon(screen, (60, 150, 60), leaf_points)
        pygame.draw.polygon(screen, (90, 180, 90), 
                          [(cx - 1, cy + 9), (cx + 2, cy + 11), (cx - 1, cy + 11)])
        
        petal_positions = [
            (cx - petal_radius // 2, cy - 7),
            (cx + petal_radius // 2, cy - 7),
            (cx, cy - petal_radius - 3),
            (cx, cy + 2)
        ]
        
        petal_shadow_surf = pygame.Surface((petal_radius * 2 + 4, petal_radius * 2 + 4), pygame.SRCALPHA)
        for px, py in petal_positions:
            local_x = px - (cx - petal_radius - 2)
            local_y = py - (cy - petal_radius - 5)
            pygame.draw.circle(petal_shadow_surf, (0, 0, 0, 30), 
                             (local_x + 1, local_y + 1), petal_radius)
        screen.blit(petal_shadow_surf, (cx - petal_radius - 2, cy - petal_radius - 5))
        
        for px, py in petal_positions:
            draw_soft_circle(screen, petal_color, (px, py), petal_radius)
            inner_petal_color = (
                min(int(petal_color[0] * 1.2), 255),
                min(int(petal_color[1] * 1.2), 255),
                min(int(petal_color[2] * 1.2), 255)
            )
            pygame.draw.circle(screen, inner_petal_color, (px - 1, py - 1), petal_radius // 2)
        
        center_shadow_surf = pygame.Surface((petal_radius + 4, petal_radius + 4), pygame.SRCALPHA)
        pygame.draw.circle(center_shadow_surf, (0, 0, 0, 30), 
                         (petal_radius // 2 + 2, petal_radius // 2 + 2), petal_radius // 2)
        screen.blit(center_shadow_surf, (cx - petal_radius // 2 - 1, cy - 5 - petal_radius // 2 - 1))
        
        draw_soft_circle(screen, center_color, (cx, cy - 5), petal_radius // 2)
        pygame.draw.circle(screen, (255, 240, 150), (cx - 1, cy - 6), petal_radius // 4)
    
    def draw_decoration_health_bar(self, screen, dec):
        if not dec.get("attackable", False) or dec.get("destroyed", False):
            return
        
        max_health = dec.get("max_health", 1)
        current_health = dec.get("health", max_health)
        
        if current_health >= max_health:
            return
        
        x = dec["grid_x"] * GRID_SIZE
        y = dec["grid_y"] * GRID_SIZE
        
        bar_width = GRID_SIZE - 10
        bar_height = 6
        bar_x = x + 5
        bar_y = y - 8
        
        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        
        health_ratio = current_health / max_health
        fill_width = int(bar_width * health_ratio)
        
        if health_ratio > 0.5:
            color = GREEN
        elif health_ratio > 0.25:
            color = YELLOW
        else:
            color = RED
        
        pygame.draw.rect(screen, color, (bar_x, bar_y, fill_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)
    
    def draw_stream(self, screen, stream):
        cells = stream["cells"]
        
        for (grid_x, grid_y) in cells:
            x = grid_x * GRID_SIZE
            y = grid_y * GRID_SIZE
            cx = x + GRID_SIZE // 2
            cy = y + GRID_SIZE // 2
            
            pygame.draw.rect(screen, WATER_BLUE, (x, y, GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, WATER_BLUE_LIGHT, 
                           (x + 2, y + 2, GRID_SIZE - 4, GRID_SIZE - 4), border_radius=2)
            
            highlight1 = pygame.Surface((20, 12), pygame.SRCALPHA)
            pygame.draw.ellipse(highlight1, (200, 230, 255, 100), (0, 0, 20, 12))
            screen.blit(highlight1, (x + 8, y + 10))
            
            highlight2 = pygame.Surface((15, 8), pygame.SRCALPHA)
            pygame.draw.ellipse(highlight2, (220, 240, 255, 80), (0, 0, 15, 8))
            screen.blit(highlight2, (x + 22, y + 25))
    
    def draw_decoration(self, screen, dec):
        if dec.get("destroyed", False):
            return
        
        x = dec["grid_x"] * GRID_SIZE
        y = dec["grid_y"] * GRID_SIZE
        dec_type = dec["type"]
        size = dec["size"]
        variation = dec["variation"]
        
        if dec_type == "tree":
            self.draw_tree(screen, x, y, size, variation, dec)
        elif dec_type == "bush":
            self.draw_bush(screen, x, y, size, variation, dec)
        elif dec_type == "rock":
            self.draw_rock(screen, x, y, size, variation, dec)
        elif dec_type == "flower":
            self.draw_flower(screen, x, y, size, variation, dec)
        
        self.draw_decoration_health_bar(screen, dec)
    
    def is_path(self, grid_x, grid_y):
        return (grid_x, grid_y) in self.path_grid
    
    def get_start_point(self):
        if self.path_points:
            return self.path_points[0]
        return (0, 0)
    
    def get_path_points(self):
        return self.path_points
    
    def draw_3d_tile(self, screen, x, y, base_color, is_path=False, is_water=False):
        tile_height = TILE_HEIGHT
        
        shadow_color = tuple(max(int(c * SIDE_COLOR_FACTOR), 0) for c in base_color)
        highlight_color = tuple(min(int(c * HIGHLIGHT_COLOR_FACTOR), 255) for c in base_color)
        top_color = tuple(min(int(c * TOP_COLOR_FACTOR), 255) for c in base_color)
        
        if is_water:
            water_shadow = (
                max(int(base_color[0] * 0.7), 0),
                max(int(base_color[1] * 0.8), 0),
                max(int(base_color[2] * 0.9), 0)
            )
            pygame.draw.rect(screen, water_shadow, (x + 2, y + 2, GRID_SIZE, GRID_SIZE), border_radius=2)
        
        pygame.draw.rect(screen, shadow_color, (x + 2, y + 2, GRID_SIZE, GRID_SIZE), border_radius=2)
        
        pygame.draw.rect(screen, base_color, (x, y, GRID_SIZE, GRID_SIZE), border_radius=2)
        
        pygame.draw.rect(screen, top_color, (x + 1, y + 1, GRID_SIZE - 2, GRID_SIZE - 2), border_radius=1)
        
        pygame.draw.rect(screen, highlight_color, (x + 2, y + 2, GRID_SIZE - 4, 2))
        pygame.draw.rect(screen, highlight_color, (x + 2, y + 2, 2, GRID_SIZE - 4))
        
        pygame.draw.rect(screen, shadow_color, (x + 2, y + GRID_SIZE - 4, GRID_SIZE - 4, 2))
        pygame.draw.rect(screen, shadow_color, (x + GRID_SIZE - 4, y + 2, 2, GRID_SIZE - 4))
        
        if is_path:
            inner_color = tuple(min(int(c * 0.95), 255) for c in base_color)
            pygame.draw.rect(screen, inner_color, (x + 4, y + 4, GRID_SIZE - 8, GRID_SIZE - 8), border_radius=2)
            
            inner_highlight = tuple(min(int(c * 1.05), 255) for c in base_color)
            pygame.draw.rect(screen, inner_highlight, (x + 5, y + 5, GRID_SIZE - 10, 1), border_radius=1)
        
        if is_water:
            current_time = pygame.time.get_ticks()
            wave_offset = math.sin(current_time / 300) * 2
            
            wave1_surf = pygame.Surface((GRID_SIZE - 8, GRID_SIZE - 8), pygame.SRCALPHA)
            pygame.draw.ellipse(wave1_surf, (255, 255, 255, 40), 
                              (4 + int(wave_offset), 4 + int(wave_offset), 
                               GRID_SIZE - 16 - int(wave_offset * 2), GRID_SIZE - 16 - int(wave_offset * 2)))
            screen.blit(wave1_surf, (x + 4, y + 4))
            
            wave2_surf = pygame.Surface((GRID_SIZE - 12, GRID_SIZE - 12), pygame.SRCALPHA)
            pygame.draw.ellipse(wave2_surf, (200, 240, 255, 30), 
                              (2 - int(wave_offset), 2 - int(wave_offset), 
                               GRID_SIZE - 16 + int(wave_offset), GRID_SIZE - 16 + int(wave_offset)))
            screen.blit(wave2_surf, (x + 6, y + 6))
    
    def draw(self, screen):
        random.seed(self.current_level * 42)
        
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                grid_x = x
                grid_y = y
                px = x * GRID_SIZE
                py = y * GRID_SIZE
                
                if self.grid[y][x] == 1:
                    self.draw_3d_tile(screen, px, py, PATH_BROWN_SOFT, is_path=True)
                    
                    pygame.draw.rect(screen, PATH_BROWN_SOFT_LIGHT, 
                                   (px + 3, py + 3, GRID_SIZE - 6, GRID_SIZE - 6), border_radius=2)
                    
                    seed = x * 100 + y
                    if seed % 4 == 0:
                        pygame.draw.circle(screen, PATH_BROWN_SOFT_LIGHT, (px + 12, py + 16), 3)
                    elif seed % 4 == 1:
                        pygame.draw.circle(screen, PATH_BROWN_SOFT_DARK, (px + 28, py + 28), 2)
                    
                    pygame.draw.rect(screen, PATH_BROWN_SOFT_DARK, (px, py, GRID_SIZE, GRID_SIZE), 1)
                else:
                    seed = x * 100 + y
                    if seed % 5 == 0:
                        base_color = GRASS_GREEN_SOFT_DARK
                    elif seed % 5 == 1:
                        base_color = GRASS_GREEN_SOFT_LIGHT
                    else:
                        base_color = GRASS_GREEN_SOFT
                    
                    self.draw_3d_tile(screen, px, py, base_color, is_path=False)
                    
                    if seed % 8 == 0:
                        pygame.draw.circle(screen, GRASS_GREEN_SOFT_LIGHT, (px + 12, py + 17), 2)
                    if seed % 12 == 0:
                        pygame.draw.circle(screen, GRASS_GREEN_SOFT_DARK, (px + 32, py + 27), 2)
                    
                    pygame.draw.rect(screen, GRASS_GREEN_SOFT_DARK, (px, py, GRID_SIZE, GRID_SIZE), 1)
        
        for stream in self.streams:
            self.draw_stream(screen, stream)
        
        for dec in self.decorations:
            self.draw_decoration(screen, dec)
        
        if self.path_points:
            start = self.path_points[0]
            end = self.path_points[-1]
            
            start_x = start[0] - GRID_SIZE // 2
            start_y = start[1] - GRID_SIZE // 2
            pygame.draw.rect(screen, START_GREEN, (start_x, start_y, GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, (100, 255, 100), 
                           (start_x + 4, start_y + 4, GRID_SIZE - 8, GRID_SIZE - 8), border_radius=2)
            pygame.draw.rect(screen, WHITE, (start_x, start_y, GRID_SIZE, GRID_SIZE), 2)
            
            start_font = pygame.font.Font(None, 28)
            start_text = start_font.render("S", True, WHITE)
            start_text_rect = start_text.get_rect(center=(start[0], start[1]))
            screen.blit(start_text, start_text_rect)
            
            end_x = end[0] - GRID_SIZE // 2
            end_y = end[1] - GRID_SIZE // 2
            pygame.draw.rect(screen, END_RED, (end_x, end_y, GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, (255, 100, 100), 
                           (end_x + 4, end_y + 4, GRID_SIZE - 8, GRID_SIZE - 8), border_radius=2)
            pygame.draw.rect(screen, WHITE, (end_x, end_y, GRID_SIZE, GRID_SIZE), 2)
            
            end_font = pygame.font.Font(None, 28)
            end_text = end_font.render("E", True, WHITE)
            end_text_rect = end_text.get_rect(center=(end[0], end[1]))
            screen.blit(end_text, end_text_rect)
