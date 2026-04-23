import pygame
import math
from config import *


class Tower:
    def __init__(self, grid_x, grid_y, tower_type):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * GRID_SIZE + GRID_SIZE // 2
        self.y = grid_y * GRID_SIZE + GRID_SIZE // 2
        self.tower_type = tower_type
        
        config = TOWER_TYPES[tower_type]
        self.name = config["name"]
        self.damage = config["damage"]
        self.range = config["range"]
        self.fire_rate = config["fire_rate"]
        self.element = config["element"]
        self.color = config["color"]
        self.upgrade_cost = config["upgrade_cost"]
        self.damage_upgrade = config["damage_upgrade"]
        self.range_upgrade = config["range_upgrade"]
        
        self.level = 1
        self.last_fire_time = 0
        self.target = None
        
        self.slow_effect = config.get("slow_effect", None)
        self.slow_duration = config.get("slow_duration", None)
        self.chain_count = config.get("chain_count", 0)
        
        self.pierce = config.get("pierce", False)
        self.poison_damage = config.get("poison_damage", 0)
        self.poison_duration = config.get("poison_duration", 0)
        self.arrow_count = config.get("arrow_count", 1)
        self.aoe_radius = config.get("aoe_radius", 0)
        self.splash_radius = config.get("splash_radius", 0)
        self.splash_damage = config.get("splash_damage", 0.5)
    
    def upgrade(self):
        self.level += 1
        self.damage += self.damage_upgrade
        self.range += self.range_upgrade
        self.upgrade_cost = int(self.upgrade_cost * 1.5)
    
    def get_upgrade_cost(self):
        return self.upgrade_cost
    
    def can_upgrade(self):
        return self.level < 5
    
    def find_target(self, enemies):
        best_target = None
        max_progress = -1
        
        for enemy in enemies:
            distance = math.sqrt((enemy.x - self.x) ** 2 + (enemy.y - self.y) ** 2)
            if distance <= self.range:
                progress = enemy.current_path_index
                if progress > max_progress:
                    max_progress = progress
                    best_target = enemy
        
        self.target = best_target
        return best_target
    
    def fire(self, enemies, current_time):
        if current_time - self.last_fire_time < self.fire_rate:
            return []
        
        if not self.target or self.target.health <= 0:
            self.find_target(enemies)
        
        if not self.target:
            return []
        
        self.last_fire_time = current_time
        affected_enemies = [self.target]
        
        if self.arrow_count > 1:
            targets_in_range = []
            for enemy in enemies:
                if enemy.health > 0:
                    distance = math.sqrt((enemy.x - self.x) ** 2 + (enemy.y - self.y) ** 2)
                    if distance <= self.range:
                        targets_in_range.append((enemy, enemy.current_path_index))
            
            targets_in_range.sort(key=lambda x: x[1], reverse=True)
            selected_targets = [t[0] for t in targets_in_range[:self.arrow_count]]
            
            for target in selected_targets:
                if target not in affected_enemies:
                    affected_enemies.append(target)
                target.take_damage(self.damage, self.element)
                
                if self.slow_effect and self.slow_duration:
                    target.apply_slow(self.slow_effect, self.slow_duration, current_time)
                    
                if self.poison_damage > 0 and self.poison_duration > 0:
                    target.apply_poison(self.poison_damage, self.poison_duration, current_time)
        
        elif self.aoe_radius > 0:
            for enemy in enemies:
                if enemy.health > 0:
                    distance = math.sqrt((enemy.x - self.x) ** 2 + (enemy.y - self.y) ** 2)
                    if distance <= self.aoe_radius:
                        if enemy not in affected_enemies:
                            affected_enemies.append(enemy)
                        enemy.take_damage(self.damage, self.element)
        
        else:
            self.target.take_damage(self.damage, self.element)
            
            if self.slow_effect and self.slow_duration:
                self.target.apply_slow(self.slow_effect, self.slow_duration, current_time)
                
            if self.poison_damage > 0 and self.poison_duration > 0:
                self.target.apply_poison(self.poison_damage, self.poison_duration, current_time)
            
            if self.pierce:
                dx = self.target.x - self.x
                dy = self.target.y - self.y
                line_length = math.sqrt(dx * dx + dy * dy)
                if line_length > 0:
                    dx = dx / line_length
                    dy = dy / line_length
                    
                    for enemy in enemies:
                        if enemy != self.target and enemy.health > 0:
                            ex = enemy.x - self.x
                            ey = enemy.y - self.y
                            proj = ex * dx + ey * dy
                            if proj > 0:
                                perp_dist = abs(ex * dy - ey * dx)
                                if perp_dist < 20 and proj < self.range:
                                    if enemy not in affected_enemies:
                                        affected_enemies.append(enemy)
                                    enemy.take_damage(self.damage * 0.7, self.element)
            
            if self.splash_radius > 0:
                for enemy in enemies:
                    if enemy != self.target and enemy.health > 0:
                        distance = math.sqrt((enemy.x - self.target.x) ** 2 + (enemy.y - self.target.y) ** 2)
                        if distance <= self.splash_radius:
                            if enemy not in affected_enemies:
                                affected_enemies.append(enemy)
                            enemy.take_damage(self.damage * self.splash_damage, self.element)
        
        if self.chain_count > 0 and self.target:
            remaining_chains = self.chain_count
            last_target = self.target
            
            for _ in range(remaining_chains):
                nearest_enemy = None
                min_distance = 100
                
                for enemy in enemies:
                    if enemy != last_target and enemy not in affected_enemies and enemy.health > 0:
                        distance = math.sqrt((enemy.x - last_target.x) ** 2 + (enemy.y - last_target.y) ** 2)
                        if distance < min_distance:
                            min_distance = distance
                            nearest_enemy = enemy
                
                if nearest_enemy:
                    nearest_enemy.take_damage(self.damage * 0.5, self.element)
                    affected_enemies.append(nearest_enemy)
                    last_target = nearest_enemy
        
        return affected_enemies
    
    def update(self, enemies, current_time):
        self.find_target(enemies)
        return self.fire(enemies, current_time)
    
    def draw_icon(self, screen):
        center_x = self.grid_x * GRID_SIZE + GRID_SIZE // 2
        center_y = self.grid_y * GRID_SIZE + GRID_SIZE // 2
        base_size = GRID_SIZE - 8
        size = base_size + (self.level - 1) * 4
        
        level_brightness = min(40 + (self.level - 1) * 15, 100)
        brighter_color = tuple(min(c + level_brightness, 255) for c in self.color)
        
        if self.tower_type == "arrow":
            pygame.draw.rect(screen, self.color, 
                           (center_x - size//2 + 4, center_y - size//4, 
                            size - 8, size//2))
            pygame.draw.polygon(screen, self.color,
                              [(center_x + size//2 - 4, center_y - size//3),
                               (center_x + size//2 + 6, center_y),
                               (center_x + size//2 - 4, center_y + size//3)])
            pygame.draw.polygon(screen, WHITE,
                              [(center_x - size//2 + 4, center_y - size//6),
                               (center_x - size//2 + 4, center_y + size//6),
                               (center_x - size//2 - 2, center_y)])
        
        elif self.tower_type == "fire":
            pygame.draw.polygon(screen, self.color,
                              [(center_x, center_y - size//2 + 2),
                               (center_x - size//4, center_y + size//4),
                               (center_x + size//4, center_y + size//4)])
            pygame.draw.polygon(screen, ORANGE,
                              [(center_x, center_y - size//3),
                               (center_x - size//6, center_y + size//6),
                               (center_x + size//6, center_y + size//6)])
            pygame.draw.polygon(screen, YELLOW,
                              [(center_x, center_y - size//6),
                               (center_x - size//10, center_y + size//10),
                               (center_x + size//10, center_y + size//10)])
        
        elif self.tower_type == "water":
            pygame.draw.polygon(screen, self.color,
                              [(center_x, center_y - size//2 + 2),
                               (center_x - size//2 + 4, center_y + size//4),
                               (center_x, center_y + size//2 - 2),
                               (center_x + size//2 - 4, center_y + size//4)])
            pygame.draw.circle(screen, (100, 200, 255),
                             (center_x - 4, center_y), 4)
            pygame.draw.circle(screen, (150, 220, 255),
                             (center_x + 4, center_y + 4), 3)
        
        elif self.tower_type == "earth":
            pygame.draw.rect(screen, (101, 67, 33),
                           (center_x - size//2 + 2, center_y + size//6,
                            size - 4, size//3))
            pygame.draw.polygon(screen, self.color,
                              [(center_x - size//2 + 2, center_y + size//6),
                               (center_x, center_y - size//2 + 2),
                               (center_x + size//2 - 2, center_y + size//6)])
            pygame.draw.rect(screen, (80, 50, 20),
                           (center_x - size//6, center_y - size//6,
                            size//3, size//4))
        
        elif self.tower_type == "air":
            pygame.draw.line(screen, self.color,
                           (center_x - size//4, center_y - size//3),
                           (center_x + size//6, center_y - size//6), 6)
            pygame.draw.line(screen, self.color,
                           (center_x + size//6, center_y - size//6),
                           (center_x - size//6, center_y + size//6), 6)
            pygame.draw.line(screen, self.color,
                           (center_x - size//6, center_y + size//6),
                           (center_x + size//4, center_y + size//3), 6)
            pygame.draw.line(screen, YELLOW,
                           (center_x - size//6, center_y - size//6),
                           (center_x + size//10, center_y), 3)
            pygame.draw.line(screen, YELLOW,
                           (center_x - size//10, center_y + size//10),
                           (center_x + size//6, center_y + size//4), 3)
        
        elif self.tower_type == "laser":
            pygame.draw.rect(screen, self.color,
                           (center_x - size//6, center_y - size//2,
                            size//3, size))
            pygame.draw.rect(screen, DARK_GRAY,
                           (center_x - size//4, center_y + size//4,
                            size//2, size//4))
            pygame.draw.line(screen, RED,
                           (center_x, center_y - size//2),
                           (center_x, center_y - size), 3)
            pygame.draw.circle(screen, (255, 100, 100),
                             (center_x, center_y - size//2), 4)
        
        elif self.tower_type == "poison":
            pygame.draw.circle(screen, self.color,
                             (center_x, center_y), size//2)
            pygame.draw.circle(screen, (0, 80, 0),
                             (center_x, center_y), size//3)
            pygame.draw.circle(screen, (0, 150, 0),
                             (center_x, center_y), size//4)
            for i in range(3):
                offset_y = -size//3 + i * size//4
                pygame.draw.circle(screen, (50, 200, 50),
                                 (center_x + (i-1)*size//6, center_y + offset_y), 3)
        
        elif self.tower_type == "multi":
            pygame.draw.rect(screen, self.color,
                           (center_x - size//2, center_y - size//4,
                            size, size//2))
            pygame.draw.polygon(screen, self.color,
                              [(center_x - size//3, center_y - size//4),
                               (center_x - size//3, center_y - size//2),
                               (center_x, center_y - size//3)])
            pygame.draw.polygon(screen, self.color,
                              [(center_x, center_y - size//4),
                               (center_x, center_y - size//2),
                               (center_x + size//3, center_y - size//3)])
            pygame.draw.polygon(screen, self.color,
                              [(center_x + size//3, center_y - size//4),
                               (center_x + size//3, center_y - size//2),
                               (center_x + size//2, center_y - size//3)])
        
        elif self.tower_type == "ice":
            pygame.draw.polygon(screen, self.color,
                              [(center_x, center_y - size//2),
                               (center_x - size//4, center_y - size//4),
                               (center_x - size//2, center_y),
                               (center_x - size//4, center_y + size//4),
                               (center_x, center_y + size//2),
                               (center_x + size//4, center_y + size//4),
                               (center_x + size//2, center_y),
                               (center_x + size//4, center_y - size//4)])
            pygame.draw.circle(screen, (200, 240, 255),
                             (center_x, center_y), size//4)
            for i in range(4):
                angle = i * 90
                pygame.draw.line(screen, WHITE,
                               (center_x, center_y),
                               (int(center_x + size//3 * math.cos(math.radians(angle))),
                                int(center_y + size//3 * math.sin(math.radians(angle)))), 2)
        
        elif self.tower_type == "sun":
            pygame.draw.circle(screen, ORANGE,
                             (center_x, center_y), size//2)
            pygame.draw.circle(screen, YELLOW,
                             (center_x, center_y), size//3)
            pygame.draw.circle(screen, WHITE,
                             (center_x, center_y), size//6)
            for i in range(8):
                angle = i * 45
                start_x = int(center_x + size//3 * math.cos(math.radians(angle)))
                start_y = int(center_y + size//3 * math.sin(math.radians(angle)))
                end_x = int(center_x + size//2 * math.cos(math.radians(angle)))
                end_y = int(center_y + size//2 * math.sin(math.radians(angle)))
                pygame.draw.line(screen, YELLOW, (start_x, start_y), (end_x, end_y), 3)
        
        elif self.tower_type == "crystal":
            pygame.draw.polygon(screen, self.color,
                              [(center_x, center_y - size//2),
                               (center_x - size//3, center_y),
                               (center_x, center_y + size//2),
                               (center_x + size//3, center_y)])
            pygame.draw.polygon(screen, (200, 100, 255),
                              [(center_x, center_y - size//3),
                               (center_x - size//5, center_y),
                               (center_x, center_y + size//3),
                               (center_x + size//5, center_y)])
            pygame.draw.line(screen, WHITE,
                           (center_x - size//6, center_y - size//4),
                           (center_x + size//6, center_y - size//4), 2)
            pygame.draw.line(screen, WHITE,
                           (center_x - size//4, center_y),
                           (center_x + size//4, center_y), 2)
        
        elif self.tower_type == "cannon":
            pygame.draw.rect(screen, self.color,
                           (center_x - size//3, center_y,
                            size//1.5, size//3))
            pygame.draw.circle(screen, self.color,
                             (center_x - size//4, center_y), size//3)
            pygame.draw.rect(screen, (80, 80, 80),
                           (center_x, center_y - size//8,
                            size//2, size//4))
            pygame.draw.circle(screen, BLACK,
                             (center_x + size//2, center_y), size//6)
            pygame.draw.rect(screen, (60, 60, 60),
                           (center_x - size//3, center_y + size//6,
                            size//1.5, size//6))
        
        base_rect = pygame.Rect(self.grid_x * GRID_SIZE + 2, 
                                self.grid_y * GRID_SIZE + 2,
                                GRID_SIZE - 4, GRID_SIZE - 4)
        pygame.draw.rect(screen, DARK_GRAY, base_rect, 2)
    
    def draw(self, screen, is_selected=False):
        base_rect = pygame.Rect(self.grid_x * GRID_SIZE + 4, 
                                self.grid_y * GRID_SIZE + 4,
                                GRID_SIZE - 8, GRID_SIZE - 8)
        pygame.draw.rect(screen, (50, 50, 50), base_rect)
        
        self.draw_icon(screen)
        
        if self.element:
            element_color = ELEMENT_COLORS.get(self.element, WHITE)
            pygame.draw.rect(screen, element_color,
                            (self.grid_x * GRID_SIZE + 2, self.grid_y * GRID_SIZE + 2,
                             GRID_SIZE - 4, GRID_SIZE - 4), 2)
        
        if self.level > 1:
            level_border_color = self.color
            if self.level >= 3:
                level_border_color = GOLD
            if self.level >= 5:
                level_border_color = (255, 50, 50)
            
            border_offset = (self.level - 1) * 2
            pygame.draw.rect(screen, level_border_color,
                            (self.grid_x * GRID_SIZE + 2 - border_offset, 
                             self.grid_y * GRID_SIZE + 2 - border_offset,
                             GRID_SIZE - 4 + border_offset * 2, 
                             GRID_SIZE - 4 + border_offset * 2), 2)
        
        if self.level >= 3:
            center_x = self.grid_x * GRID_SIZE + GRID_SIZE // 2
            center_y = self.grid_y * GRID_SIZE + GRID_SIZE // 2
            star_count = self.level - 2
            
            for i in range(star_count):
                star_x = center_x - (star_count - 1) * 6 + i * 12
                star_y = self.grid_y * GRID_SIZE + GRID_SIZE - 6
                
                if self.level >= 5:
                    pygame.draw.circle(screen, (255, 215, 0), (star_x, star_y), 5)
                    pygame.draw.circle(screen, (255, 255, 100), (star_x, star_y), 3)
                else:
                    pygame.draw.polygon(screen, GOLD, [
                        (star_x, star_y - 5),
                        (star_x + 3, star_y),
                        (star_x, star_y + 5),
                        (star_x - 3, star_y)
                    ])
        
        if self.level > 1:
            font = pygame.font.Font(None, 16)
            level_bg = pygame.Rect(self.grid_x * GRID_SIZE, self.grid_y * GRID_SIZE, 18, 18)
            pygame.draw.rect(screen, (0, 0, 0, 180), level_bg, border_radius=3)
            
            if self.level >= 5:
                level_color = (255, 50, 50)
            elif self.level >= 3:
                level_color = GOLD
            else:
                level_color = WHITE
            
            level_text = font.render(str(self.level), True, level_color)
            text_rect = level_text.get_rect(center=level_bg.center)
            screen.blit(level_text, text_rect)
        
        if is_selected:
            pygame.draw.rect(screen, YELLOW,
                            (self.grid_x * GRID_SIZE, self.grid_y * GRID_SIZE,
                             GRID_SIZE, GRID_SIZE), 3)
            
            pygame.draw.circle(screen, YELLOW, (self.x, self.y), self.range, 2)
        
        if self.target and self.target.health > 0:
            pygame.draw.line(screen, self.color, (self.x, self.y),
                           (int(self.target.x), int(self.target.y)), 3)


class TowerManager:
    def __init__(self, game_map):
        self.game_map = game_map
        self.towers = []
        self.tower_grid = {}
    
    def place_tower(self, grid_x, grid_y, tower_type, gold):
        if not self.game_map.can_place_tower(grid_x, grid_y):
            return False
        
        config = TOWER_TYPES[tower_type]
        if gold < config["cost"]:
            return False
        
        if (grid_x, grid_y) in self.tower_grid:
            return False
        
        tower = Tower(grid_x, grid_y, tower_type)
        self.towers.append(tower)
        self.tower_grid[(grid_x, grid_y)] = tower
        
        return True
    
    def get_tower_at(self, grid_x, grid_y):
        return self.tower_grid.get((grid_x, grid_y))
    
    def sell_tower(self, tower):
        if tower in self.towers:
            self.towers.remove(tower)
            del self.tower_grid[(tower.grid_x, tower.grid_y)]
            return int(TOWER_TYPES[tower.tower_type]["cost"] * 0.5)
        return 0
    
    def upgrade_tower(self, tower):
        if tower.can_upgrade():
            tower.upgrade()
            return True
        return False
    
    def update(self, enemies, current_time):
        for tower in self.towers:
            tower.update(enemies, current_time)
    
    def draw(self, screen):
        for tower in self.towers:
            tower.draw(screen)
