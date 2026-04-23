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
        
        trunk_width = size // 5
        trunk_height = size // 2
        trunk_x = cx - trunk_width // 2
        trunk_y = cy - trunk_height // 4
        
        trunk_surf = pygame.Surface((trunk_width + 4, trunk_height + 4), pygame.SRCALPHA)
        for i in range(trunk_width // 2, -1, -1):
            factor = i / (trunk_width // 2)
            trunk_color = lerp_color(TREE_TRUNK_BROWN_LIGHT, TREE_TRUNK_BROWN, 1 - factor)
            pygame.draw.rect(trunk_surf, trunk_color, 
                           (trunk_width // 2 - i + 2, 2, i * 2, trunk_height))
        screen.blit(trunk_surf, (trunk_x - 2, trunk_y - 2))
        
        canopy_radius = size // 2
        canopy_y = cy - trunk_height // 2 - 5
        
        if variation == 0:
            draw_soft_circle(screen, TREE_CANOPY_GREEN, (cx, canopy_y), canopy_radius)
            draw_soft_circle(screen, TREE_CANOPY_GREEN_LIGHT, 
                           (cx + 3, canopy_y - 5), canopy_radius // 2)
        elif variation == 1:
            triangle_surf = pygame.Surface((canopy_radius * 2 + 20, canopy_radius * 2 + 20), pygame.SRCALPHA)
            tcx = canopy_radius + 10
            tcy = canopy_radius + 10
            
            points = [
                (tcx, tcy - canopy_radius - 5),
                (tcx - canopy_radius, tcy + canopy_radius // 2),
                (tcx + canopy_radius, tcy + canopy_radius // 2)
            ]
            
            for layer in range(5, 0, -1):
                factor = layer / 5
                color = lerp_color(TREE_CANOPY_GREEN_LIGHT, TREE_CANOPY_GREEN, 1 - factor)
                offset = int((5 - layer) * 3)
                layer_points = [
                    (points[0][0], points[0][1] + offset),
                    (points[1][0] - offset, points[1][1] - offset // 2),
                    (points[2][0] + offset, points[2][1] - offset // 2)
                ]
                pygame.draw.polygon(triangle_surf, color, layer_points)
            
            screen.blit(triangle_surf, (cx - tcx, canopy_y - tcy + 5))
        else:
            draw_soft_circle(screen, TREE_CANOPY_GREEN, 
                           (cx - 6, canopy_y), canopy_radius // 1.5)
            draw_soft_circle(screen, TREE_CANOPY_GREEN, 
                           (cx + 6, canopy_y), canopy_radius // 1.5)
            draw_soft_circle(screen, TREE_CANOPY_GREEN_LIGHT, 
                           (cx, canopy_y - 5), canopy_radius // 1.5)
    
    def draw_bush(self, screen, x, y, size, variation):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        colors = [BUSH_GREEN, BUSH_GREEN_LIGHT, BUSH_GREEN_DARK]
        base_color = colors[variation]
        
        draw_soft_circle(screen, base_color, (cx, cy), size // 2)
        draw_soft_circle(screen, lerp_color(base_color, BUSH_GREEN_LIGHT, 0.3), 
                       (cx + 4, cy - 3), size // 3)
        
        if variation == 0:
            draw_soft_circle(screen, (100, 180, 100), 
                           (cx - 5, cy + 3), size // 4)
    
    def draw_rock(self, screen, x, y, size, variation):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        if variation == 0:
            draw_soft_ellipse(screen, ROCK_GRAY, 
                            (cx - size // 2, cy - size // 3, size, int(size // 1.5)))
            highlight_surf = pygame.Surface((size, int(size // 1.5)), pygame.SRCALPHA)
            pygame.draw.ellipse(highlight_surf, (ROCK_GRAY_LIGHT[0], ROCK_GRAY_LIGHT[1], ROCK_GRAY_LIGHT[2], 100),
                              (size // 6, size // 6, size // 3, size // 4))
            screen.blit(highlight_surf, (cx - size // 2, cy - size // 3))
        else:
            triangle_surf = pygame.Surface((size + 10, size + 10), pygame.SRCALPHA)
            tcx = size // 2 + 5
            tcy = size // 2 + 5
            
            points = [
                (tcx, tcy - size // 2),
                (tcx - size // 2, tcy + size // 3),
                (tcx + size // 2, tcy + size // 3)
            ]
            
            for layer in range(4, 0, -1):
                factor = layer / 4
                color = lerp_color(ROCK_GRAY_LIGHT, ROCK_GRAY, 1 - factor)
                offset = int((4 - layer) * 4)
                layer_points = [
                    (points[0][0], points[0][1] + offset),
                    (points[1][0] - offset, points[1][1] - offset // 2),
                    (points[2][0] + offset, points[2][1] - offset // 2)
                ]
                pygame.draw.polygon(triangle_surf, color, layer_points)
            
            screen.blit(triangle_surf, (cx - tcx, cy - tcy))
        
        highlight_surf = pygame.Surface((6, 6), pygame.SRCALPHA)
        pygame.draw.circle(highlight_surf, (200, 200, 210, 150), (3, 3), 3)
        screen.blit(highlight_surf, (cx - size // 6 - 3, cy - size // 6 - 3))
    
    def draw_flower(self, screen, x, y, size, variation):
        cx = x + GRID_SIZE // 2
        cy = y + GRID_SIZE // 2
        
        colors = [(255, 182, 193), (255, 255, 150), (255, 105, 180), (180, 150, 255)]
        petal_color = colors[variation % len(colors)]
        center_color = (255, 220, 100)
        
        stem_start = cy - 5
        stem_end = cy + GRID_SIZE // 2 - 2
        
        for i in range(3):
            offset = i - 1
            stem_color = lerp_color((50, 160, 50), (30, 120, 30), abs(offset) / 2)
            pygame.draw.line(screen, stem_color, 
                           (cx + offset, stem_start), 
                           (cx + offset, stem_end), 2)
        
        leaf_points = [
            (cx, cy + 8),
            (cx + 10, cy + 18),
            (cx, cy + 12)
        ]
        leaf_surf = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.polygon(leaf_surf, (60, 150, 60), 
                          [(5, 5), (18, 15), (5, 10)])
        screen.blit(leaf_surf, (cx, cy + 5))
        
        petal_radius = size // 4
        petal_positions = [
            (cx - petal_radius // 2, cy - 8),
            (cx + petal_radius // 2, cy - 8),
            (cx, cy - petal_radius - 3),
            (cx, cy + 2)
        ]
        
        for px, py in petal_positions:
            draw_soft_circle(screen, petal_color, (px, py), petal_radius)
        
        draw_soft_circle(screen, center_color, (cx, cy - 5), petal_radius // 2)
    
    def draw_stream(self, screen, stream):
        cells = stream["cells"]
        
        for (grid_x, grid_y) in cells:
            x = grid_x * GRID_SIZE
            y = grid_y * GRID_SIZE
            cx = x + GRID_SIZE // 2
            cy = y + GRID_SIZE // 2
            
            water_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            
            for i in range(GRID_SIZE // 2, 0, -1):
                factor = i / (GRID_SIZE // 2)
                color = lerp_color(WATER_CYAN, WATER_BLUE_DARK, 1 - factor)
                pygame.draw.rect(water_surf, color + (int(200 * factor + 100),),
                               (GRID_SIZE // 2 - i, GRID_SIZE // 2 - i, i * 2, i * 2))
            
            screen.blit(water_surf, (x, y))
            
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
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                
                if self.grid[y][x] == 1:
                    path_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
                    
                    for i in range(GRID_SIZE, 0, -1):
                        factor = i / GRID_SIZE
                        color = lerp_color(PATH_BROWN_SOFT_LIGHT, PATH_BROWN_SOFT_DARK, 1 - factor)
                        border = int((GRID_SIZE - i) / 2)
                        pygame.draw.rect(path_surf, color, 
                                       (border, border, GRID_SIZE - border * 2, GRID_SIZE - border * 2))
                    
                    screen.blit(path_surf, (x * GRID_SIZE, y * GRID_SIZE))
                    
                    seed = x * 100 + y
                    if seed % 4 == 0:
                        detail_surf = pygame.Surface((10, 10), pygame.SRCALPHA)
                        pygame.draw.circle(detail_surf, PATH_BROWN_SOFT_LIGHT + (150,), (5, 5), 4)
                        screen.blit(detail_surf, (x * GRID_SIZE + 8, y * GRID_SIZE + 12))
                    elif seed % 4 == 1:
                        detail_surf = pygame.Surface((8, 8), pygame.SRCALPHA)
                        pygame.draw.circle(detail_surf, PATH_BROWN_SOFT_DARK + (120,), (4, 4), 3)
                        screen.blit(detail_surf, (x * GRID_SIZE + 25, y * GRID_SIZE + 25))
                else:
                    grass_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
                    
                    seed = x * 100 + y
                    if seed % 5 == 0:
                        base_color = GRASS_GREEN_SOFT_DARK
                    elif seed % 5 == 1:
                        base_color = GRASS_GREEN_SOFT_LIGHT
                    else:
                        base_color = GRASS_GREEN_SOFT
                    
                    variation = random.random()
                    if variation < 0.3:
                        color_variation = lerp_color(base_color, GRASS_GREEN_SOFT_DARK, 0.2)
                    elif variation < 0.6:
                        color_variation = lerp_color(base_color, GRASS_GREEN_SOFT_LIGHT, 0.2)
                    else:
                        color_variation = base_color
                    
                    pygame.draw.rect(grass_surf, color_variation, (0, 0, GRID_SIZE, GRID_SIZE))
                    
                    if seed % 8 == 0:
                        grass_detail = pygame.Surface((6, 6), pygame.SRCALPHA)
                        pygame.draw.circle(grass_detail, GRASS_GREEN_SOFT_LIGHT + (100,), (3, 3), 2)
                        screen.blit(grass_detail, (x * GRID_SIZE + 10, y * GRID_SIZE + 15))
                    if seed % 12 == 0:
                        grass_detail = pygame.Surface((5, 5), pygame.SRCALPHA)
                        pygame.draw.circle(grass_detail, GRASS_GREEN_SOFT_DARK + (80,), (2, 2), 2)
                        screen.blit(grass_detail, (x * GRID_SIZE + 30, y * GRID_SIZE + 25))
                    
                    border_color = lerp_color(color_variation, GRASS_GREEN_SOFT_DARK, 0.3)
                    pygame.draw.rect(grass_surf, border_color, (0, 0, GRID_SIZE, GRID_SIZE), 1)
                    
                    screen.blit(grass_surf, (x * GRID_SIZE, y * GRID_SIZE))
        
        for stream in self.streams:
            self.draw_stream(screen, stream)
        
        for dec in self.decorations:
            self.draw_decoration(screen, dec)
        
        if self.path_points:
            start = self.path_points[0]
            end = self.path_points[-1]
            
            start_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            for i in range(GRID_SIZE // 2, 0, -1):
                factor = i / (GRID_SIZE // 2)
                color = lerp_color((100, 255, 100), START_GREEN, 1 - factor)
                border = int((GRID_SIZE - i * 2) / 2)
                pygame.draw.rect(start_surf, color, 
                               (border, border, GRID_SIZE - border * 2, GRID_SIZE - border * 2))
            
            screen.blit(start_surf, (start[0] - GRID_SIZE // 2, start[1] - GRID_SIZE // 2))
            
            start_font = pygame.font.Font(None, 28)
            start_text = start_font.render("S", True, WHITE)
            start_text_rect = start_text.get_rect(center=(start[0], start[1]))
            screen.blit(start_text, start_text_rect)
            
            end_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            for i in range(GRID_SIZE // 2, 0, -1):
                factor = i / (GRID_SIZE // 2)
                color = lerp_color((255, 100, 100), END_RED, 1 - factor)
                border = int((GRID_SIZE - i * 2) / 2)
                pygame.draw.rect(end_surf, color, 
                               (border, border, GRID_SIZE - border * 2, GRID_SIZE - border * 2))
            
            screen.blit(end_surf, (end[0] - GRID_SIZE // 2, end[1] - GRID_SIZE // 2))
            
            end_font = pygame.font.Font(None, 28)
            end_text = end_font.render("E", True, WHITE)
            end_text_rect = end_text.get_rect(center=(end[0], end[1]))
            screen.blit(end_text, end_text_rect)
