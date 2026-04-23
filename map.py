import pygame
from config import *


class GameMap:
    def __init__(self):
        self.path = 0
        self.grid = []
        self.path_points = []
        self.path_grid = set()
        self.load_map(0)
    
    def load_map(self, map_index):
        self.grid = [[0 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        
        if map_index == 0:
            self.create_classic_path()
        elif map_index == 1:
            self.create_s_path()
        elif map_index == 2:
            self.create_z_path()
        else:
            self.create_classic_path()
    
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
        
        for y in range(2, GRID_ROWS // 2 + 1):
            self.grid[y][GRID_COLS // 3] = 1
            self.path_grid.add((GRID_COLS // 3, y))
            self.path_points.append(((GRID_COLS // 3) * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2))
        
        for x in range(GRID_COLS // 3, 2 * GRID_COLS // 3):
            self.grid[GRID_ROWS // 2][x] = 1
            self.path_grid.add((x, GRID_ROWS // 2))
            self.path_points.append((x * GRID_SIZE + GRID_SIZE // 2, (GRID_ROWS // 2) * GRID_SIZE + GRID_SIZE // 2))
        
        for y in range(GRID_ROWS // 2, GRID_ROWS - 3, -1):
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
        return True
    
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
        
        if self.path_points:
            start = self.path_points[0]
            end = self.path_points[-1]
            
            start_rect = pygame.Rect(start[0] - GRID_SIZE // 2, start[1] - GRID_SIZE // 2, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, START_GREEN, start_rect)
            pygame.draw.rect(screen, WHITE, start_rect, 3)
            
            start_font = pygame.font.Font(None, 24)
            start_text = start_font.render("START", True, WHITE)
            start_text_rect = start_text.get_rect(center=(start[0], start[1]))
            screen.blit(start_text, start_text_rect)
            
            end_rect = pygame.Rect(end[0] - GRID_SIZE // 2, end[1] - GRID_SIZE // 2, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, END_RED, end_rect)
            pygame.draw.rect(screen, WHITE, end_rect, 3)
            
            end_font = pygame.font.Font(None, 24)
            end_text = end_font.render("END", True, WHITE)
            end_text_rect = end_text.get_rect(center=(end[0], end[1]))
            screen.blit(end_text, end_text_rect)
