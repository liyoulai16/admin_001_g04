import pygame
from config import *


class Trap:
    def __init__(self, grid_x, grid_y, trap_type):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * GRID_SIZE + GRID_SIZE // 2
        self.y = grid_y * GRID_SIZE + GRID_SIZE // 2
        self.trap_type = trap_type
        
        config = TRAP_TYPES[trap_type]
        self.name = config["name"]
        self.damage = config.get("damage", 0)
        self.slow_amount = config.get("slow_amount", None)
        self.duration = config["duration"]
        self.color = config["color"]
        
        self.end_time = 0
        self.activated = False
        self.damaged_enemies = set()
    
    def activate(self, current_time):
        if not self.activated:
            self.activated = True
            self.end_time = current_time + self.duration
    
    def is_active(self, current_time):
        if not self.activated:
            return False
        return current_time < self.end_time
    
    def update(self, current_time, enemies):
        if not self.activated:
            self.activate(current_time)
        
        if not self.is_active(current_time):
            return False
        
        for enemy in enemies:
            enemy_grid_x = int(enemy.x // GRID_SIZE)
            enemy_grid_y = int(enemy.y // GRID_SIZE)
            
            if enemy_grid_x == self.grid_x and enemy_grid_y == self.grid_y:
                if self.damage > 0 and enemy not in self.damaged_enemies:
                    enemy.take_damage(self.damage)
                    self.damaged_enemies.add(enemy)
                
                if self.slow_amount:
                    enemy.apply_slow(self.slow_amount, 2000, current_time)
        
        return True
    
    def draw(self, screen, current_time):
        if not self.is_active(current_time) and self.activated:
            return
        
        rect = pygame.Rect(self.grid_x * GRID_SIZE + 5, self.grid_y * GRID_SIZE + 5,
                          GRID_SIZE - 10, GRID_SIZE - 10)
        
        alpha = 180 if self.is_active(current_time) else 100
        surface = pygame.Surface((GRID_SIZE - 10, GRID_SIZE - 10), pygame.SRCALPHA)
        color_with_alpha = (*self.color, alpha)
        surface.fill(color_with_alpha)
        screen.blit(surface, (self.grid_x * GRID_SIZE + 5, self.grid_y * GRID_SIZE + 5))
        
        pygame.draw.rect(screen, WHITE, rect, 2)


class TrapManager:
    def __init__(self, game_map):
        self.game_map = game_map
        self.traps = []
        self.trap_grid = {}
    
    def place_trap(self, grid_x, grid_y, trap_type, gold):
        if not self.game_map.is_path(grid_x, grid_y):
            return False
        
        config = TRAP_TYPES[trap_type]
        if gold < config["cost"]:
            return False
        
        if (grid_x, grid_y) in self.trap_grid:
            return False
        
        trap = Trap(grid_x, grid_y, trap_type)
        self.traps.append(trap)
        self.trap_grid[(grid_x, grid_y)] = trap
        
        return True
    
    def update(self, current_time, enemies):
        for trap in self.traps[:]:
            if not trap.update(current_time, enemies):
                self.traps.remove(trap)
                del self.trap_grid[(trap.grid_x, trap.grid_y)]
    
    def draw(self, screen):
        current_time = pygame.time.get_ticks()
        for trap in self.traps:
            trap.draw(screen, current_time)
