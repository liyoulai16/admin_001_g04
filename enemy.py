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
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
        
        if self.element:
            element_color = ELEMENT_COLORS.get(self.element, WHITE)
            pygame.draw.circle(screen, element_color, (int(self.x), int(self.y)), self.size + 2, 2)
        
        if self.slowed:
            pygame.draw.circle(screen, BLUE, (int(self.x), int(self.y)), self.size + 4, 2)
        
        if self.poisoned:
            pygame.draw.circle(screen, DARK_GREEN, (int(self.x), int(self.y)), self.size + 6, 2)
        
        bar_width = self.size * 2
        bar_height = 4
        bar_x = int(self.x - bar_width // 2)
        bar_y = int(self.y - self.size - 10)
        
        pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, bar_height))
        health_ratio = self.health / self.max_health
        if health_ratio > 0.5:
            health_color = GREEN
        elif health_ratio > 0.25:
            health_color = YELLOW
        else:
            health_color = RED
        pygame.draw.rect(screen, health_color, (bar_x, bar_y, int(bar_width * health_ratio), bar_height))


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
