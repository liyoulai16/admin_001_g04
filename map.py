import pygame
from config import *
import random


class GameMap:
    def __init__(self):
        self.path = 0
        self.grid = []
        self.path_points = []
        self.path_grid = set()
        self.decorations = []
        self.streams = []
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
        trunk_width = size // 4
        trunk_height = size // 2
        
        trunk_rect = pygame.Rect(
            x + GRID_SIZE // 2 - trunk_width // 2,
            y + GRID_SIZE // 2,
            trunk_width,
            trunk_height
        )
        pygame.draw.rect(screen, (101, 67, 33), trunk_rect)
        
        canopy_colors = [(34, 139, 34), (50, 160, 50), (60, 170, 60)]
        canopy_color = canopy_colors[variation]
        
        if variation == 0:
            pygame.draw.circle(screen, canopy_color,
                             (x + GRID_SIZE // 2, y + GRID_SIZE // 3), size // 2)
            pygame.draw.circle(screen, (80, 180, 80),
                             (x + GRID_SIZE // 2 + 3, y + GRID_SIZE // 3 - 3), size // 4)
        elif variation == 1:
            pygame.draw.polygon(screen, canopy_color,
                              [(x + GRID_SIZE // 2, y + 2),
                               (x + GRID_SIZE // 2 - size // 2, y + GRID_SIZE // 2),
                               (x + GRID_SIZE // 2 + size // 2, y + GRID_SIZE // 2)])
        else:
            pygame.draw.circle(screen, canopy_color,
                             (x + GRID_SIZE // 2 - 5, y + GRID_SIZE // 3), size // 3)
            pygame.draw.circle(screen, canopy_color,
                             (x + GRID_SIZE // 2 + 5, y + GRID_SIZE // 3), size // 3)
            pygame.draw.circle(screen, (70, 160, 70),
                             (x + GRID_SIZE // 2, y + GRID_SIZE // 4), size // 3)
    
    def draw_bush(self, screen, x, y, size, variation):
        colors = [(46, 125, 50), (56, 142, 60), (67, 160, 71)]
        color = colors[variation]
        
        pygame.draw.circle(screen, color,
                         (x + GRID_SIZE // 2, y + GRID_SIZE // 2), size // 2)
        pygame.draw.circle(screen, (color[0] + 20, color[1] + 20, color[2] + 20),
                         (x + GRID_SIZE // 2 + 3, y + GRID_SIZE // 2 - 2), size // 4)
    
    def draw_rock(self, screen, x, y, size, variation):
        colors = [(128, 128, 128), (105, 105, 105), (150, 150, 150)]
        color = colors[variation]
        
        if variation == 0:
            pygame.draw.ellipse(screen, color,
                              (x + GRID_SIZE // 2 - size // 2, 
                               y + GRID_SIZE // 2 - size // 3,
                               size, size // 1.5))
        else:
            pygame.draw.polygon(screen, color,
                              [(x + GRID_SIZE // 2, y + GRID_SIZE // 2 - size // 2),
                               (x + GRID_SIZE // 2 - size // 2, y + GRID_SIZE // 2 + size // 3),
                               (x + GRID_SIZE // 2 + size // 2, y + GRID_SIZE // 2 + size // 3)])
        
        highlight_color = (color[0] + 30, color[1] + 30, color[2] + 30)
        pygame.draw.circle(screen, highlight_color,
                         (x + GRID_SIZE // 2 - size // 6, 
                          y + GRID_SIZE // 2 - size // 6), 3)
    
    def draw_flower(self, screen, x, y, size, variation):
        colors = [(255, 192, 203), (255, 255, 0), (255, 105, 180), (147, 112, 219)]
        petal_color = colors[variation % len(colors)]
        center_color = (255, 215, 0)
        
        pygame.draw.line(screen, (34, 139, 34),
                       (x + GRID_SIZE // 2, y + GRID_SIZE // 2),
                       (x + GRID_SIZE // 2, y + GRID_SIZE - 5), 2)
        
        leaf_points = [
            (x + GRID_SIZE // 2, y + GRID_SIZE // 2 + 8),
            (x + GRID_SIZE // 2 + 8, y + GRID_SIZE // 2 + 15),
            (x + GRID_SIZE // 2, y + GRID_SIZE // 2 + 12)
        ]
        pygame.draw.polygon(screen, (34, 139, 34), leaf_points)
        
        petal_size = size // 3
        pygame.draw.circle(screen, petal_color,
                         (x + GRID_SIZE // 2 - petal_size // 2, y + GRID_SIZE // 2 - 5),
                         petal_size // 2)
        pygame.draw.circle(screen, petal_color,
                         (x + GRID_SIZE // 2 + petal_size // 2, y + GRID_SIZE // 2 - 5),
                         petal_size // 2)
        pygame.draw.circle(screen, petal_color,
                         (x + GRID_SIZE // 2, y + GRID_SIZE // 2 - petal_size // 2),
                         petal_size // 2)
        pygame.draw.circle(screen, petal_color,
                         (x + GRID_SIZE // 2, y + GRID_SIZE // 2 + 3),
                         petal_size // 2)
        pygame.draw.circle(screen, center_color,
                         (x + GRID_SIZE // 2, y + GRID_SIZE // 2 - 3),
                         petal_size // 3)
    
    def draw_stream(self, screen, stream):
        cells = stream["cells"]
        width = stream["width"]
        
        for (grid_x, grid_y) in cells:
            x = grid_x * GRID_SIZE
            y = grid_y * GRID_SIZE
            
            water_base = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, WATER_BLUE, water_base)
            
            highlight_color = (100, 180, 255)
            pygame.draw.ellipse(screen, highlight_color,
                              (x + 5, y + 5, 15, 8))
            pygame.draw.ellipse(screen, (150, 200, 255),
                              (x + 20, y + 20, 10, 6))
            
            pygame.draw.rect(screen, (40, 120, 200), water_base, 1)
    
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
        import random
        
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                
                if self.grid[y][x] == 1:
                    pygame.draw.rect(screen, PATH_BROWN, rect)
                    
                    if (x + y) % 3 == 0:
                        pygame.draw.rect(screen, PATH_BROWN_LIGHT, 
                                       (x * GRID_SIZE + 5, y * GRID_SIZE + 5, 8, 8))
                    elif (x + y) % 3 == 1:
                        pygame.draw.rect(screen, PATH_BROWN_DARK,
                                       (x * GRID_SIZE + 25, y * GRID_SIZE + 25, 6, 6))
                    
                    pygame.draw.rect(screen, PATH_BROWN_DARK, rect, 1)
                else:
                    seed = x * 100 + y
                    if seed % 5 == 0:
                        pygame.draw.rect(screen, GRASS_GREEN_DARK, rect)
                    elif seed % 5 == 1:
                        pygame.draw.rect(screen, GRASS_GREEN_LIGHT, rect)
                    else:
                        pygame.draw.rect(screen, GRASS_GREEN, rect)
                    
                    if seed % 7 == 0:
                        pygame.draw.circle(screen, GRASS_GREEN_LIGHT,
                                         (x * GRID_SIZE + 10, y * GRID_SIZE + 15), 3)
                    if seed % 11 == 0:
                        pygame.draw.circle(screen, GRASS_GREEN_DARK,
                                         (x * GRID_SIZE + 30, y * GRID_SIZE + 25), 2)
                    
                    pygame.draw.rect(screen, GRASS_GREEN_DARK, rect, 1)
        
        for stream in self.streams:
            self.draw_stream(screen, stream)
        
        for dec in self.decorations:
            self.draw_decoration(screen, dec)
        
        if self.path_points:
            start = self.path_points[0]
            end = self.path_points[-1]
            
            start_rect = pygame.Rect(start[0] - GRID_SIZE // 2, start[1] - GRID_SIZE // 2, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, START_GREEN, start_rect)
            pygame.draw.rect(screen, WHITE, start_rect, 3)
            
            start_font = pygame.font.Font(None, 28)
            start_text = start_font.render("S", True, WHITE)
            start_text_rect = start_text.get_rect(center=(start[0], start[1]))
            screen.blit(start_text, start_text_rect)
            
            end_rect = pygame.Rect(end[0] - GRID_SIZE // 2, end[1] - GRID_SIZE // 2, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, END_RED, end_rect)
            pygame.draw.rect(screen, WHITE, end_rect, 3)
            
            end_font = pygame.font.Font(None, 28)
            end_text = end_font.render("E", True, WHITE)
            end_text_rect = end_text.get_rect(center=(end[0], end[1]))
            screen.blit(end_text, end_text_rect)
