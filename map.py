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
        for y in range(GRID_ROWS):
            for x in range(GRID_COLS):
                rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                if self.grid[y][x] == 1:
                    pygame.draw.rect(screen, DARK_GRAY, rect)
                    pygame.draw.rect(screen, GRAY, rect, 1)
                else:
                    pygame.draw.rect(screen, LIGHT_GRAY, rect)
                    pygame.draw.rect(screen, GRAY, rect, 1)
        
        if self.path_points:
            start = self.path_points[0]
            end = self.path_points[-1]
            
            start_rect = pygame.Rect(start[0] - GRID_SIZE // 2, start[1] - GRID_SIZE // 2, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, GREEN, start_rect)
            
            end_rect = pygame.Rect(end[0] - GRID_SIZE // 2, end[1] - GRID_SIZE // 2, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, RED, end_rect)
