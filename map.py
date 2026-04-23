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
        self.load_map(0)
    
    def load_map(self, map_index):
        self.grid = [[0 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        self.decorations = []
        self.streams = []
        
        if map_index == 0:
            self.create_classic_path()
        elif map_index == 1:
            self.create_s_path()
        elif map_index == 2:
            self.create_z_path()
        else:
            self.create_classic_path()
        
        self.generate_decorations()
        self.generate_streams()
    
    def create_classic_path(self):
        self.path_points = []
        self.path_grid = set()
        
        path_x = 0
        path_y = 5
        
        for x in range(GRID_COLS // 4):
            self.grid[path_y][x] = 1
            self.path_grid.add((x, path_y))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, path_y * GRID_SIZE + GRID_SIZE // 2))
        
        for y in range(path_y, GRID_ROWS - 3):
            self.grid[y][GRID_COLS // 4] = 1
            self.path_grid.add((GRID_COLS // 4, y))
            self.path_points.append(((GRID_COLS // 4) * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2))
        
        for x in range(GRID_COLS // 4, 3 * GRID_COLS // 4):
            self.grid[GRID_ROWS - 3][x] = 1
            self.path_grid.add((x, GRID_ROWS - 3))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, (GRID_ROWS - 3) * GRID_SIZE + GRID_SIZE // 2))
        
        for y in range(GRID_ROWS - 3, 2, -1):
            self.grid[y][3 * GRID_COLS // 4] = 1
            self.path_grid.add((3 * GRID_COLS // 4, y))
            self.path_points.append(((3 * GRID_COLS // 4) * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2))
        
        for x in range(3 * GRID_COLS // 4, GRID_COLS):
            self.grid[2][x] = 1
            self.path_grid.add((x, 2))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, 2 * GRID_SIZE + GRID_SIZE // 2))
    
    def create_s_path(self):
        self.path_points = []
        self.path_grid = set()
        
        for x in range(GRID_COLS // 2):
            self.grid[2][x] = 1
            self.path_grid.add((x, 2))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, 2 * GRID_SIZE + GRID_SIZE // 2))
        
        for y in range(2, GRID_ROWS - 2):
            self.grid[y][GRID_COLS // 2] = 1
            self.path_grid.add((GRID_COLS // 2, y))
            self.path_points.append(((GRID_COLS // 2) * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2))
        
        for x in range(GRID_COLS // 2, GRID_COLS):
            self.grid[GRID_ROWS - 2][x] = 1
            self.path_grid.add((x, GRID_ROWS - 2))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, (GRID_ROWS - 2) * GRID_SIZE + GRID_SIZE // 2))
    
    def create_z_path(self):
        self.path_points = []
        self.path_grid = set()
        
        for x in range(GRID_COLS // 3):
            self.grid[2][x] = 1
            self.path_grid.add((x, 2))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, 2 * GRID_SIZE + GRID_SIZE // 2))
        
        for y in range(2, GRID_ROWS // 2):
            self.grid[y][GRID_COLS // 3] = 1
            self.path_grid.add((GRID_COLS // 3, y))
            self.path_points.append(((GRID_COLS // 3) * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2))
        
        for x in range(GRID_COLS // 3, 2 * GRID_COLS // 3):
            self.grid[GRID_ROWS // 2][x] = 1
            self.path_grid.add((x, GRID_ROWS // 2))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, (GRID_ROWS // 2) * GRID_SIZE + GRID_SIZE // 2))
        
        for y in range(GRID_ROWS // 2, GRID_ROWS - 3):
            self.grid[y][2 * GRID_COLS // 3] = 1
            self.path_grid.add((2 * GRID_COLS // 3, y))
            self.path_points.append(((2 * GRID_COLS // 3) * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2))
        
        for x in range(2 * GRID_COLS // 3, GRID_COLS):
            self.grid[GRID_ROWS - 3][x] = 1
            self.path_grid.add((x, GRID_ROWS - 3))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, (GRID_ROWS - 3) * GRID_SIZE + GRID_SIZE // 2))
    
    def can_place_tower(self, grid_x, grid_y):
        if grid_x < 0 or grid_x >= GRID_COLS or grid_y < 0 or grid_y >= GRID_ROWS:
            return False
        if (grid_x, grid_y) in self.path_grid:
            return False
        if self.grid[grid_y][grid_x] != 0:
            return False
        if self.is_decoration(grid_x, grid_y):
            return False
        return True
    
    def is_decoration(self, grid_x, grid_y):
        for dec in self.decorations:
            if dec["grid_x"] == grid_x and dec["grid_y"] == grid_y:
                return True
        return False
    
    def generate_decorations(self):
        random.seed(42)
        self.decorations = []
        
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                if (x, y) not in self.path_grid:
                    if random.random() < 0.08:
                        dec_type = random.choice(["tree", "bush", "rock", "flower"])
                        self.decorations.append({
                            "grid_x": x,
                            "grid_y": y,
                            "type": dec_type,
                            "size": random.randint(20, 35),
                            "variation": random.randint(0, 2)
                        })
    
    def generate_streams(self):
        random.seed(42)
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
    
    def draw_tree(self, screen, x, y, size, variation):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        trunk_width = max(size // 5, 3)
        trunk_height = max(size // 2, 8)
        trunk_x = cx - trunk_width // 2
        trunk_y = cy - trunk_height // 4
        
        pygame.draw.rect(screen, TREE_TRUNK_BROWN, 
                        (trunk_x, trunk_y, trunk_width, trunk_height))
        pygame.draw.rect(screen, TREE_TRUNK_BROWN_LIGHT, 
                        (trunk_x + 1, trunk_y + 1, trunk_width - 2, trunk_height - 2), border_radius=1)
        
        canopy_radius = max(size // 2, 8)
        canopy_y = cy - trunk_height // 2 - 5
        
        if variation == 0:
            pygame.draw.circle(screen, TREE_CANOPY_GREEN, (cx, canopy_y), canopy_radius)
            pygame.draw.circle(screen, TREE_CANOPY_GREEN_LIGHT, 
                             (cx + 3, canopy_y - 5), canopy_radius // 2)
        elif variation == 1:
            points = [
                (cx, canopy_y - canopy_radius),
                (cx - canopy_radius, canopy_y + canopy_radius // 2),
                (cx + canopy_radius, canopy_y + canopy_radius // 2)
            ]
            pygame.draw.polygon(screen, TREE_CANOPY_GREEN, points)
            inner_points = [
                (cx, canopy_y - canopy_radius + 5),
                (cx - canopy_radius + 5, canopy_y + canopy_radius // 2 - 3),
                (cx + canopy_radius - 5, canopy_y + canopy_radius // 2 - 3)
            ]
            pygame.draw.polygon(screen, TREE_CANOPY_GREEN_LIGHT, inner_points)
        else:
            small_radius = canopy_radius // 1.5
            pygame.draw.circle(screen, TREE_CANOPY_GREEN, (cx - 6, canopy_y), int(small_radius))
            pygame.draw.circle(screen, TREE_CANOPY_GREEN, (cx + 6, canopy_y), int(small_radius))
            pygame.draw.circle(screen, TREE_CANOPY_GREEN_LIGHT, (cx, canopy_y - 5), int(small_radius))
    
    def draw_bush(self, screen, x, y, size, variation):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        colors = [BUSH_GREEN, BUSH_GREEN_LIGHT, BUSH_GREEN_DARK]
        base_color = colors[variation]
        radius = max(size // 2, 6)
        
        pygame.draw.circle(screen, base_color, (cx, cy), radius)
        pygame.draw.circle(screen, lerp_color(base_color, BUSH_GREEN_LIGHT, 0.3), 
                         (cx + 3, cy - 2), radius // 2)
        
        if variation == 0:
            pygame.draw.circle(screen, (100, 180, 100), (cx - 4, cy + 2), radius // 3)
    
    def draw_rock(self, screen, x, y, size, variation):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        ellipse_w = size
        ellipse_h = int(size // 1.5)
        
        if variation == 0:
            pygame.draw.ellipse(screen, ROCK_GRAY, 
                              (cx - ellipse_w // 2, cy - ellipse_h // 2, ellipse_w, ellipse_h))
            pygame.draw.ellipse(screen, ROCK_GRAY_LIGHT,
                              (cx - ellipse_w // 2 + 2, cy - ellipse_h // 2 + 2, 
                               ellipse_w - 4, ellipse_h - 4))
        else:
            points = [
                (cx, cy - size // 2),
                (cx - size // 2, cy + size // 3),
                (cx + size // 2, cy + size // 3)
            ]
            pygame.draw.polygon(screen, ROCK_GRAY, points)
            inner_points = [
                (cx, cy - size // 2 + 3),
                (cx - size // 2 + 4, cy + size // 3 - 2),
                (cx + size // 2 - 4, cy + size // 3 - 2)
            ]
            pygame.draw.polygon(screen, ROCK_GRAY_LIGHT, inner_points)
        
        pygame.draw.circle(screen, (180, 180, 190), 
                         (cx - size // 6, cy - size // 6), 2)
    
    def draw_flower(self, screen, x, y, size, variation):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        colors = [(255, 182, 193), (255, 255, 150), (255, 105, 180), (180, 150, 255)]
        petal_color = colors[variation % len(colors)]
        center_color = (255, 220, 100)
        
        pygame.draw.line(screen, (50, 160, 50), (cx, cy - 5), 
                        (cx, cy + GRID_SIZE // 2 - 2), 2)
        
        leaf_points = [
            (cx, cy + 8),
            (cx + 8, cy + 16),
            (cx, cy + 12)
        ]
        pygame.draw.polygon(screen, (60, 150, 60), leaf_points)
        
        petal_radius = max(size // 4, 3)
        petal_positions = [
            (cx - petal_radius // 2, cy - 7),
            (cx + petal_radius // 2, cy - 7),
            (cx, cy - petal_radius - 3),
            (cx, cy + 2)
        ]
        
        for px, py in petal_positions:
            pygame.draw.circle(screen, petal_color, (px, py), petal_radius)
        
        pygame.draw.circle(screen, center_color, (cx, cy - 5), petal_radius // 2)
    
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
        x = dec["grid_x"] * GRID_SIZE
        y = dec["grid_y"] * GRID_SIZE
        dec_type = dec["type"]
        size = dec["size"]
        variation = dec["variation"]
        
        if dec_type == "tree":
            self.draw_tree(screen, x, y, size, variation)
        elif dec_type == "bush":
            self.draw_bush(screen, x, y, size, variation)
        elif dec_type == "rock":
            self.draw_rock(screen, x, y, size, variation)
        elif dec_type == "flower":
            self.draw_flower(screen, x, y, size, variation)
    
    def is_path(self, grid_x, grid_y):
        return (grid_x, grid_y) in self.path_grid
    
    def get_start_point(self):
        if self.path_points:
            return self.path_points[0]
        return (0, 0)
    
    def get_path_points(self):
        return self.path_points
    
    def draw(self, screen):
        random.seed(42)
        
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                grid_x = x
                grid_y = y
                px = x * GRID_SIZE
                py = y * GRID_SIZE
                
                if self.grid[y][x] == 1:
                    pygame.draw.rect(screen, PATH_BROWN_SOFT, (px, py, GRID_SIZE, GRID_SIZE))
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
                    
                    pygame.draw.rect(screen, base_color, (px, py, GRID_SIZE, GRID_SIZE))
                    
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
