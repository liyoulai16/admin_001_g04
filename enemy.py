import pygame
import math
from config import *


class Enemy:
    def __init__(self, enemy_type, path_points):
        self.enemy_type = enemy_type
        config = ENEMY_TYPES[enemy_type]
        
        self.name = config["name"]
        self.max_health = config["health"]
        self.health = config["health"]
        self.speed = config["speed"]
        self.gold = config["gold"]
        self.element = config["element"]
        self.color = config["color"]
        self.size = config["size"]
        
        self.path_points = path_points
        self.current_path_index = 0
        
        if path_points:
            self.x, self.y = path_points[0]
        else:
            self.x, self.y = 0, 0
        
        self.reached_end = False
        self.slowed = False
        self.slow_amount = 1.0
        self.slow_end_time = 0
        
        self.poisoned = False
        self.poison_damage = 0
        self.poison_end_time = 0
        self.last_poison_tick = 0
        
        self.effects = []
    
    def apply_slow(self, amount, duration, current_time):
        self.slowed = True
        self.slow_amount = min(self.slow_amount, amount)
        self.slow_end_time = max(self.slow_end_time, current_time + duration)
    
    def apply_poison(self, damage, duration, current_time):
        self.poisoned = True
        self.poison_damage = max(self.poison_damage, damage)
        self.poison_end_time = max(self.poison_end_time, current_time + duration)
        if self.last_poison_tick == 0:
            self.last_poison_tick = current_time
    
    def take_damage(self, damage, attacker_element=None):
        if attacker_element and self.element:
            if ELEMENT_ADVANTAGE.get(attacker_element) == self.element:
                damage *= 1.5
            elif ELEMENT_DISADVANTAGE.get(attacker_element) == self.element:
                damage *= 0.7
        
        self.health -= damage
    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        if self.slowed and current_time >= self.slow_end_time:
            self.slowed = False
            self.slow_amount = 1.0
        
        if self.poisoned and current_time >= self.poison_end_time:
            self.poisoned = False
            self.poison_damage = 0
            self.last_poison_tick = 0
        
        if self.poisoned and current_time - self.last_poison_tick >= 500:
            self.health -= self.poison_damage
            self.last_poison_tick = current_time
        
        actual_speed = self.speed * self.slow_amount
        
        if self.current_path_index < len(self.path_points) - 1:
            target_x, target_y = self.path_points[self.current_path_index + 1]
            
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance > 0:
                move_x = (dx / distance) * actual_speed
                move_y = (dy / distance) * actual_speed
                self.x += move_x
                self.y += move_y
                
                if math.sqrt((target_x - self.x) ** 2 + (target_y - self.y) ** 2) < actual_speed:
                    self.current_path_index += 1
        else:
            self.reached_end = True
    
    def draw(self, screen):
        current_time = pygame.time.get_ticks()
        x = int(self.x)
        y = int(self.y)
        size = self.size
        
        shadow_offset = 3
        pygame.draw.circle(screen, (20, 20, 20, 100), (x + shadow_offset, y + shadow_offset), size)
        
        if self.enemy_type == "basic":
            pygame.draw.circle(screen, self.color, (x, y), size)
            pygame.draw.circle(screen, tuple(min(c + 30, 255) for c in self.color), (x - 2, y - 2), size - 2)
            pygame.draw.circle(screen, BLACK, (x - size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, BLACK, (x + size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, WHITE, (x - size // 3 + 1, y - size // 4 - 1), size // 8)
            pygame.draw.circle(screen, WHITE, (x + size // 3 + 1, y - size // 4 - 1), size // 8)
            pygame.draw.arc(screen, BLACK, (x - size // 2, y, size, size // 2), 0, math.pi, 2)
        
        elif self.enemy_type == "fast":
            pygame.draw.polygon(screen, tuple(max(c - 40, 0) for c in self.color), [
                (x + 2, y - size + 2),
                (x + size + 2, y + size // 2 + 2),
                (x - size + 2, y + size // 2 + 2)
            ])
            pygame.draw.polygon(screen, self.color, [
                (x, y - size),
                (x + size, y + size // 2),
                (x - size, y + size // 2)
            ])
            pygame.draw.polygon(screen, tuple(min(c + 30, 255) for c in self.color), [
                (x - 2, y - size - 2),
                (x + size - 2, y + size // 2 - 2),
                (x - size - 2, y + size // 2 - 2)
            ])
            pygame.draw.circle(screen, BLACK, (x, y), size // 4)
            for i in range(3):
                offset = int(math.sin(current_time / 100 + i) * 3)
                pygame.draw.line(screen, YELLOW, 
                               (x - size + offset, y + size // 4),
                               (x - size - 8 + offset, y + size // 4), 2)
        
        elif self.enemy_type == "tank":
            pygame.draw.rect(screen, (40, 40, 40), (x - size + 3, y - size + 3, size * 2, size * 2), border_radius=5)
            pygame.draw.rect(screen, self.color, (x - size, y - size, size * 2, size * 2), border_radius=5)
            pygame.draw.rect(screen, tuple(min(c + 20, 255) for c in self.color), 
                           (x - size + 2, y - size + 2, size - 4, size - 4), border_radius=3)
            pygame.draw.rect(screen, BLACK, (x - size, y - size, size * 2, size * 2), 3, border_radius=5)
            pygame.draw.line(screen, BLACK, (x - size, y), (x + size, y), 2)
            pygame.draw.line(screen, BLACK, (x, y - size), (x, y + size), 2)
            pygame.draw.rect(screen, (80, 80, 100), (x - size // 2, y - size - 8, size, size // 2), border_radius=3)
        
        elif self.enemy_type == "fire":
            for i in range(5):
                angle = i * 72 + current_time / 20
                flame_x = int(x + math.cos(math.radians(angle)) * (size + 5))
                flame_y = int(y + math.sin(math.radians(angle)) * (size + 5))
                pygame.draw.circle(screen, ORANGE, (flame_x, flame_y), size // 3)
                pygame.draw.circle(screen, YELLOW, (flame_x, flame_y), size // 5)
            pygame.draw.circle(screen, tuple(max(c - 30, 0) for c in self.color), (x, y), size)
            pygame.draw.circle(screen, self.color, (x, y), size - 2)
            pygame.draw.circle(screen, ORANGE, (x, y), size - 5)
            pygame.draw.circle(screen, YELLOW, (x, y), size - 8)
            pygame.draw.circle(screen, BLACK, (x - size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, BLACK, (x + size // 3, y - size // 4), size // 5)
        
        elif self.enemy_type == "water":
            pygame.draw.circle(screen, tuple(max(c - 30, 0) for c in self.color), (x, y), size)
            pygame.draw.circle(screen, self.color, (x, y), size - 2)
            wave_offset = math.sin(current_time / 200) * 3
            pygame.draw.circle(screen, (100, 200, 255), (x, y + wave_offset), size - 5)
            pygame.draw.circle(screen, (150, 220, 255), (x + size // 3, y - size // 3), size // 4)
            pygame.draw.circle(screen, (200, 240, 255), (x - size // 3, y + size // 4), size // 5)
            pygame.draw.circle(screen, WHITE, (x + size // 4, y - size // 4), size // 6)
        
        elif self.enemy_type == "earth":
            pygame.draw.rect(screen, (60, 40, 20), (x - size + 3, y - size + 3, size * 2, size * 2), border_radius=3)
            pygame.draw.rect(screen, self.color, (x - size, y - size, size * 2, size * 2), border_radius=3)
            pygame.draw.rect(screen, (80, 50, 20), (x - size + 3, y - size + 3, size * 2 - 6, size * 2 - 6), border_radius=3)
            pygame.draw.rect(screen, tuple(min(c + 20, 255) for c in self.color),
                           (x - size + 5, y - size + 5, size // 2, size // 2), border_radius=2)
            for i in range(3):
                rock_x = x - size // 2 + i * size // 2
                rock_y = y + size // 2 - i * size // 4
                pygame.draw.circle(screen, (101, 67, 33), (rock_x, rock_y), size // 4)
            pygame.draw.circle(screen, RED, (x - size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, RED, (x + size // 3, y - size // 4), size // 5)
        
        elif self.enemy_type == "air":
            float_offset = math.sin(current_time / 150) * 5
            pygame.draw.circle(screen, (50, 150, 150), (x, y + float_offset), size)
            pygame.draw.circle(screen, self.color, (x, y + float_offset), size - 2)
            pygame.draw.circle(screen, (200, 255, 255), (x, y + float_offset), size - 5)
            for i in range(4):
                angle = i * 90 + current_time / 30
                spark_x = int(x + math.cos(math.radians(angle)) * (size + 3))
                spark_y = int(y + float_offset + math.sin(math.radians(angle)) * (size + 3))
                pygame.draw.circle(screen, YELLOW, (spark_x, spark_y), size // 6)
            pygame.draw.circle(screen, (0, 100, 100), (x - size // 4, y + float_offset - size // 4), size // 6)
            pygame.draw.circle(screen, (0, 100, 100), (x + size // 4, y + float_offset - size // 4), size // 6)
        
        elif self.enemy_type == "boss":
            pulse_size = size + int(math.sin(current_time / 200) * 5)
            pygame.draw.circle(screen, (100, 50, 0), (x + 5, y + 5), pulse_size + 10)
            pygame.draw.circle(screen, (200, 100, 0), (x, y), pulse_size + 10)
            pygame.draw.circle(screen, self.color, (x, y), pulse_size)
            pygame.draw.circle(screen, (200, 80, 0), (x, y), pulse_size - 10)
            pygame.draw.circle(screen, (255, 150, 0), (x - 2, y - 2), pulse_size - 15)
            
            pygame.draw.polygon(screen, (100, 30, 0), [
                (x - size + 2, y - size + 2),
                (x - size // 2 + 2, y - size - 13),
                (x + 2, y - size + 2),
                (x + size // 2 + 2, y - size - 13),
                (x + size + 2, y - size + 2)
            ])
            pygame.draw.polygon(screen, (150, 50, 0), [
                (x - size, y - size),
                (x - size // 2, y - size - 15),
                (x, y - size),
                (x + size // 2, y - size - 15),
                (x + size, y - size)
            ])
            
            pygame.draw.circle(screen, (100, 0, 0), (x - size // 2, y - size // 4), size // 4 + 2)
            pygame.draw.circle(screen, RED, (x - size // 2, y - size // 4), size // 4)
            pygame.draw.circle(screen, (100, 0, 0), (x + size // 2, y - size // 4), size // 4 + 2)
            pygame.draw.circle(screen, RED, (x + size // 2, y - size // 4), size // 4)
            pygame.draw.circle(screen, YELLOW, (x - size // 2 + 2, y - size // 4 - 2), size // 6)
            pygame.draw.circle(screen, YELLOW, (x + size // 2 + 2, y - size // 4 - 2), size // 6)
            
            mouth_width = size
            mouth_height = size // 3
            pygame.draw.rect(screen, BLACK, (x - mouth_width // 2, y + size // 6, mouth_width, mouth_height))
            for i in range(5):
                tooth_x = x - mouth_width // 2 + i * (mouth_width // 4)
                pygame.draw.polygon(screen, (200, 200, 200), [
                    (tooth_x + 1, y + size // 6 + 1),
                    (tooth_x + mouth_width // 8 + 1, y + size // 6 + 1),
                    (tooth_x + mouth_width // 16 + 1, y + size // 6 + mouth_height // 2 + 1)
                ])
                pygame.draw.polygon(screen, WHITE, [
                    (tooth_x, y + size // 6),
                    (tooth_x + mouth_width // 8, y + size // 6),
                    (tooth_x + mouth_width // 16, y + size // 6 + mouth_height // 2)
                ])
        
        else:
            pygame.draw.circle(screen, self.color, (x, y), size)
        
        if self.element:
            element_color = ELEMENT_COLORS.get(self.element, WHITE)
            pygame.draw.circle(screen, element_color, (x, y), size + 4, 3)
        
        if self.slowed:
            slow_pulse = int(math.sin(current_time / 100) * 2)
            pygame.draw.circle(screen, BLUE, (x, y), size + 8 + slow_pulse, 2)
            ice_font = pygame.font.Font(None, size)
            ice_text = ice_font.render("❄", True, (150, 220, 255))
            ice_rect = ice_text.get_rect(center=(x, y - size - 15))
            screen.blit(ice_text, ice_rect)
        
        if self.poisoned:
            poison_pulse = int(math.sin(current_time / 150) * 3)
            pygame.draw.circle(screen, DARK_GREEN, (x, y), size + 12 + poison_pulse, 2)
            for i in range(3):
                bubble_x = x + int(math.sin(current_time / 200 + i * 2) * (size + 5))
                bubble_y = y - size - 10 - i * 5
                pygame.draw.circle(screen, (50, 200, 50), (bubble_x, bubble_y), 3)
        
        bar_width = self.size * 2 + 10
        bar_height = 8
        bar_x = int(self.x - bar_width // 2)
        bar_y = int(self.y - self.size - 25)
        
        pygame.draw.rect(screen, (20, 20, 20), (bar_x - 1, bar_y - 1, bar_width + 2, bar_height + 2), border_radius=4)
        pygame.draw.rect(screen, (40, 40, 40), (bar_x, bar_y, bar_width, bar_height), border_radius=4)
        pygame.draw.rect(screen, (60, 60, 60), (bar_x + 1, bar_y + 1, bar_width - 2, bar_height - 4), border_radius=3)
        
        health_ratio = self.health / self.max_health
        if health_ratio > 0.5:
            health_color = (0, 200, 0)
        elif health_ratio > 0.25:
            health_color = (200, 200, 0)
        else:
            health_color = (200, 0, 0)
        
        if health_ratio > 0:
            fill_width = int(bar_width * health_ratio)
            pygame.draw.rect(screen, tuple(max(c - 30, 0) for c in health_color), 
                           (bar_x + 1, bar_y + 1, fill_width - 2, bar_height - 2), border_radius=3)
            pygame.draw.rect(screen, health_color, 
                           (bar_x + 1, bar_y + 1, fill_width - 2, bar_height - 4), border_radius=2)
            pygame.draw.rect(screen, tuple(min(c + 30, 255) for c in health_color), 
                           (bar_x + 2, bar_y + 2, max(0, fill_width - 4), 2), border_radius=1)


class EnemySpawner:
    def __init__(self, game_map):
        self.game_map = game_map
        self.enemies = []
    
    def spawn_enemy(self, enemy_type):
        path_points = self.game_map.get_path_points()
        if path_points:
            enemy = Enemy(enemy_type, path_points)
            self.enemies.append(enemy)
    
    def update(self):
        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.reached_end or enemy.health <= 0:
                self.enemies.remove(enemy)
    
    def draw(self, screen):
        for enemy in self.enemies:
            enemy.draw(screen)
