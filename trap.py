import pygame
import math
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
        
        grid_x = self.grid_x * GRID_SIZE
        grid_y = self.grid_y * GRID_SIZE
        center_x = grid_x + GRID_SIZE // 2
        center_y = grid_y + GRID_SIZE // 2
        
        is_active = self.is_active(current_time)
        pulse = int((math.sin(current_time / 200) + 1) * 5) if is_active else 0
        
        if self.trap_type == "spike":
            self._draw_spike_trap(screen, current_time, grid_x, grid_y, center_x, center_y, pulse, is_active)
        elif self.trap_type == "slow":
            self._draw_slow_trap(screen, current_time, grid_x, grid_y, center_x, center_y, pulse, is_active)
    
    def _draw_spike_trap(self, screen, current_time, grid_x, grid_y, center_x, center_y, pulse, is_active):
        size = GRID_SIZE - 8
        spike_count = 5
        
        glow_surf = pygame.Surface((GRID_SIZE + 16, GRID_SIZE + 16), pygame.SRCALPHA)
        for layer in range(3, 0, -1):
            glow_radius = (size // 2) + layer * 4
            glow_alpha = 15 + layer * 5 if is_active else 5
            pygame.draw.circle(glow_surf, (80, 80, 90) + (glow_alpha,), 
                             (GRID_SIZE // 2 + 8, GRID_SIZE // 2 + 8), glow_radius)
        screen.blit(glow_surf, (grid_x - 8, grid_y - 8))
        
        base_rect = pygame.Rect(grid_x + 6, grid_y + 6, GRID_SIZE - 12, GRID_SIZE - 12)
        pygame.draw.rect(screen, (50, 50, 60), base_rect, border_radius=3)
        
        base_highlight = (70, 70, 80)
        pygame.draw.rect(screen, base_highlight, 
                        (grid_x + 7, grid_y + 7, GRID_SIZE - 14, 2), border_radius=1)
        pygame.draw.rect(screen, base_highlight, 
                        (grid_x + 7, grid_y + 7, 2, GRID_SIZE - 14), border_radius=1)
        
        base_shadow = (40, 40, 50)
        pygame.draw.rect(screen, base_shadow, 
                        (grid_x + 7, grid_y + GRID_SIZE - 9, GRID_SIZE - 14, 2), border_radius=1)
        pygame.draw.rect(screen, base_shadow, 
                        (grid_x + GRID_SIZE - 9, grid_y + 7, 2, GRID_SIZE - 14), border_radius=1)
        
        spike_height = (GRID_SIZE - 16) // 2 + pulse
        spike_width = (GRID_SIZE - 16) // (spike_count - 1)
        
        for i in range(spike_count):
            spike_x = grid_x + 8 + i * spike_width
            spike_y = grid_y + GRID_SIZE - 8
            
            if is_active:
                shadow_surf = pygame.Surface((spike_width + 4, spike_height + 8), pygame.SRCALPHA)
                pygame.draw.polygon(shadow_surf, (0, 0, 0, 40), [
                    (spike_width // 2 + 2, 0),
                    (0, spike_height + 4),
                    (spike_width + 4, spike_height + 4)
                ])
                screen.blit(shadow_surf, (spike_x - 2, spike_y - spike_height + 2))
            
            pygame.draw.polygon(screen, (60, 60, 70), [
                (spike_x + spike_width // 2, spike_y - spike_height),
                (spike_x, spike_y),
                (spike_x + spike_width, spike_y)
            ])
            
            pygame.draw.polygon(screen, (100, 100, 110), [
                (spike_x + spike_width // 2, spike_y - spike_height),
                (spike_x + spike_width // 4, spike_y - spike_height // 2),
                (spike_x + spike_width // 2, spike_y - spike_height // 3)
            ])
            
            if is_active:
                tip_glow = pygame.Surface((8, 8), pygame.SRCALPHA)
                pygame.draw.circle(tip_glow, (150, 150, 170) + (80,), (4, 4), 4)
                screen.blit(tip_glow, (spike_x + spike_width // 2 - 4, spike_y - spike_height - 4))
        
        if not is_active:
            dim_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(dim_surf, (0, 0, 0, 80), (0, 0, GRID_SIZE, GRID_SIZE))
            screen.blit(dim_surf, (grid_x, grid_y))
    
    def _draw_slow_trap(self, screen, current_time, grid_x, grid_y, center_x, center_y, pulse, is_active):
        size = GRID_SIZE - 8
        rotation = current_time / 500 if is_active else 0
        
        glow_surf = pygame.Surface((GRID_SIZE + 20, GRID_SIZE + 20), pygame.SRCALPHA)
        for layer in range(4, 0, -1):
            glow_radius = (size // 2) + layer * 5
            glow_alpha = 10 + layer * 8 if is_active else 5
            pygame.draw.circle(glow_surf, PURPLE + (glow_alpha,), 
                             (GRID_SIZE // 2 + 10, GRID_SIZE // 2 + 10), glow_radius)
        screen.blit(glow_surf, (grid_x - 10, grid_y - 10))
        
        outer_radius = size // 2
        inner_radius = outer_radius // 2
        
        bg_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        
        for i in range(6):
            angle = rotation + i * math.pi / 3
            arc_start = angle
            arc_end = angle + math.pi / 4
            
            arc_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            
            points = [(center_x - grid_x, center_y - grid_y)]
            step = 5
            for a in range(int(math.degrees(arc_start)), int(math.degrees(arc_end)) + step, step):
                rad = math.radians(a)
                px = (center_x - grid_x) + int(outer_radius * math.cos(rad))
                py = (center_y - grid_y) + int(outer_radius * math.sin(rad))
                points.append((px, py))
            
            if len(points) > 2:
                pygame.draw.polygon(arc_surf, PURPLE + (120,), points)
                pygame.draw.polygon(arc_surf, (150, 100, 180) + (80,), points[1:])
            
            inner_points = [(center_x - grid_x, center_y - grid_y)]
            for a in range(int(math.degrees(arc_start)), int(math.degrees(arc_end)) + step, step):
                rad = math.radians(a)
                px = (center_x - grid_x) + int(inner_radius * math.cos(rad))
                py = (center_y - grid_y) + int(inner_radius * math.sin(rad))
                inner_points.append((px, py))
            
            if len(inner_points) > 2:
                pygame.draw.polygon(arc_surf, (50, 0, 80) + (150,), inner_points)
            
            screen.blit(arc_surf, (grid_x, grid_y))
        
        inner_glow = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
        pygame.draw.circle(inner_glow, (100, 50, 150) + (100,), 
                         (center_x - grid_x, center_y - grid_y), inner_radius + pulse)
        pygame.draw.circle(inner_glow, (80, 0, 120) + (120,), 
                         (center_x - grid_x, center_y - grid_y), inner_radius)
        screen.blit(inner_glow, (grid_x, grid_y))
        
        symbol_size = 10
        symbol_color = (200, 150, 255)
        
        pygame.draw.line(screen, symbol_color,
                        (center_x - symbol_size, center_y - symbol_size),
                        (center_x + symbol_size, center_y + symbol_size), 3)
        pygame.draw.line(screen, symbol_color,
                        (center_x + symbol_size, center_y - symbol_size),
                        (center_x - symbol_size, center_y + symbol_size), 3)
        pygame.draw.circle(screen, symbol_color, (center_x, center_y), 6)
        
        if is_active:
            particle_count = 6
            for i in range(particle_count):
                angle = rotation + i * 2 * math.pi / particle_count
                dist = outer_radius - 5 + int(math.sin(current_time / 300 + i) * 3)
                px = center_x + int(dist * math.cos(angle))
                py = center_y + int(dist * math.sin(angle))
                
                particle_size = 3
                particle_surf = pygame.Surface((particle_size * 2 + 2, particle_size * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(particle_surf, (180, 120, 220) + (150,), 
                                 (particle_size + 1, particle_size + 1), particle_size)
                screen.blit(particle_surf, (px - particle_size - 1, py - particle_size - 1))
        
        if not is_active:
            dim_surf = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(dim_surf, (0, 0, 0, 100), (0, 0, GRID_SIZE, GRID_SIZE))
            screen.blit(dim_surf, (grid_x, grid_y))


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
