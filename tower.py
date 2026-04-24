import pygame
import math
from config import *


class Projectile:
    def __init__(self, start_x, start_y, target, damage, element, tower_type, 
                 slow_effect=None, slow_duration=None, poison_damage=0, poison_duration=0,
                 splash_radius=0, splash_damage=0.5):
        self.x = start_x
        self.y = start_y
        self.start_x = start_x
        self.start_y = start_y
        self.target = target
        self.damage = damage
        self.element = element
        self.tower_type = tower_type
        self.slow_effect = slow_effect
        self.slow_duration = slow_duration
        self.poison_damage = poison_damage
        self.poison_duration = poison_duration
        self.splash_radius = splash_radius
        self.splash_damage = splash_damage
        
        self.speed = 8.0
        self.active = True
        
        self.angle = 0
        self.update_angle()
    
    def is_decoration_target(self):
        return isinstance(self.target, dict) and "grid_x" in self.target and "grid_y" in self.target
    
    def is_enemy_target(self):
        return hasattr(self.target, 'x') and hasattr(self.target, 'y')
    
    def update_angle(self):
        if self.is_enemy_target():
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            self.angle = math.atan2(dy, dx)
        elif self.is_decoration_target():
            target_x = self.target["grid_x"] * GRID_SIZE + GRID_SIZE // 2
            target_y = self.target["grid_y"] * GRID_SIZE + GRID_SIZE // 2
            dx = target_x - self.x
            dy = target_y - self.y
            self.angle = math.atan2(dy, dx)
    
    def update(self, current_time):
        if not self.active:
            return None
        
        target_x = 0
        target_y = 0
        
        if self.is_enemy_target():
            if self.target.health <= 0:
                self.active = False
                return None
            target_x = self.target.x
            target_y = self.target.y
        elif self.is_decoration_target():
            if self.target.get("destroyed", False) or self.target.get("health", 0) <= 0:
                self.active = False
                return None
            target_x = self.target["grid_x"] * GRID_SIZE + GRID_SIZE // 2
            target_y = self.target["grid_y"] * GRID_SIZE + GRID_SIZE // 2
        
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < self.speed:
            self.active = False
            return self.apply_damage(current_time)
        
        self.x += (dx / distance) * self.speed
        self.y += (dy / distance) * self.speed
        self.angle = math.atan2(dy, dx)
        
        return None
    
    def apply_damage(self, current_time):
        result = {"enemies": [], "gold_earned": 0, "is_decoration": False}
        
        if self.is_enemy_target():
            if hasattr(self.target, 'take_damage'):
                self.target.take_damage(self.damage, self.element)
                result["enemies"].append(self.target)
                
                if self.slow_effect and self.slow_duration:
                    self.target.apply_slow(self.slow_effect, self.slow_duration, current_time)
                
                if self.poison_damage > 0 and self.poison_duration > 0:
                    self.target.apply_poison(self.poison_damage, self.poison_duration, current_time)
                
                if self.splash_radius > 0:
                    from enemy import Enemy
                    pass
        
        elif self.is_decoration_target():
            result["is_decoration"] = True
            result["gold_earned"] = 0
        
        return result
    
    def draw(self, screen):
        if not self.active:
            return
        
        current_time = pygame.time.get_ticks()
        
        if self.tower_type == "arrow":
            arrow_length = 20
            arrow_head_size = 8
            
            arrow_end_x = self.x + arrow_length * math.cos(self.angle)
            arrow_end_y = self.y + arrow_length * math.sin(self.angle)
            
            pygame.draw.line(screen, BROWN, (self.x, self.y), (arrow_end_x, arrow_end_y), 3)
            
            left_x = arrow_end_x - arrow_head_size * math.cos(self.angle - 0.5)
            left_y = arrow_end_y - arrow_head_size * math.sin(self.angle - 0.5)
            right_x = arrow_end_x - arrow_head_size * math.cos(self.angle + 0.5)
            right_y = arrow_end_y - arrow_head_size * math.sin(self.angle + 0.5)
            
            pygame.draw.polygon(screen, (180, 100, 50), [
                (arrow_end_x, arrow_end_y),
                (left_x, left_y),
                (right_x, right_y)
            ])
            
            pygame.draw.polygon(screen, WHITE, [
                (self.x, self.y),
                (self.x - 6 * math.cos(self.angle - 1.0), self.y - 6 * math.sin(self.angle - 1.0)),
                (self.x - 6 * math.cos(self.angle + 1.0), self.y - 6 * math.sin(self.angle + 1.0))
            ])
        
        elif self.tower_type == "multi":
            arrow_length = 16
            arrow_head_size = 6
            
            arrow_end_x = self.x + arrow_length * math.cos(self.angle)
            arrow_end_y = self.y + arrow_length * math.sin(self.angle)
            
            pygame.draw.line(screen, GOLD, (self.x, self.y), (arrow_end_x, arrow_end_y), 2)
            
            left_x = arrow_end_x - arrow_head_size * math.cos(self.angle - 0.5)
            left_y = arrow_end_y - arrow_head_size * math.sin(self.angle - 0.5)
            right_x = arrow_end_x - arrow_head_size * math.cos(self.angle + 0.5)
            right_y = arrow_end_y - arrow_head_size * math.sin(self.angle + 0.5)
            
            pygame.draw.polygon(screen, (200, 170, 0), [
                (arrow_end_x, arrow_end_y),
                (left_x, left_y),
                (right_x, right_y)
            ])
        
        elif self.tower_type == "cannon":
            ball_size = 8
            pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), ball_size)
            pygame.draw.circle(screen, (80, 80, 80), (int(self.x), int(self.y)), ball_size - 2)
            
            smoke_offset = int(current_time / 100) % 3
            for i in range(3):
                smoke_x = int(self.x - 15 * math.cos(self.angle) - i * 5)
                smoke_y = int(self.y - 15 * math.sin(self.angle) - i * 3)
                smoke_size = 3 + i
                pygame.draw.circle(screen, GRAY, (smoke_x, smoke_y), smoke_size)
                pygame.draw.circle(screen, (150, 150, 150), (smoke_x, smoke_y), smoke_size - 1)
        
        else:
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 5)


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
    
    def find_target(self, enemies, target_decoration=None, game_map=None, targeted_enemy=None):
        if target_decoration and game_map and not target_decoration.get("destroyed", False):
            dec_x = target_decoration["grid_x"] * GRID_SIZE + GRID_SIZE // 2
            dec_y = target_decoration["grid_y"] * GRID_SIZE + GRID_SIZE // 2
            distance = math.sqrt((dec_x - self.x) ** 2 + (dec_y - self.y) ** 2)
            if distance <= self.range:
                self.target = target_decoration
                self.is_target_decoration = True
                return target_decoration
        
        self.is_target_decoration = False
        
        if targeted_enemy and targeted_enemy.health > 0:
            distance = math.sqrt((targeted_enemy.x - self.x) ** 2 + (targeted_enemy.y - self.y) ** 2)
            if distance <= self.range:
                self.target = targeted_enemy
                self.is_target_enemy = True
                return targeted_enemy
        
        self.is_target_enemy = False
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
    
    def uses_projectiles(self):
        return self.tower_type in ["arrow", "multi", "cannon"]
    
    def fire(self, enemies, current_time, target_decoration=None, game_map=None, targeted_enemy=None, tower_manager=None):
        if current_time - self.last_fire_time < self.fire_rate:
            return []
        
        if hasattr(self, 'is_target_decoration') and self.is_target_decoration:
            if not self.target or self.target.get("destroyed", False) or self.target.get("health", 0) <= 0:
                self.find_target(enemies, target_decoration, game_map, targeted_enemy)
        elif hasattr(self, 'is_target_enemy') and self.is_target_enemy:
            if not self.target or getattr(self.target, 'health', 0) <= 0:
                self.find_target(enemies, target_decoration, game_map, targeted_enemy)
        else:
            if not self.target or getattr(self.target, 'health', 0) <= 0:
                self.find_target(enemies, target_decoration, game_map, targeted_enemy)
        
        if not self.target:
            return []
        
        self.last_fire_time = current_time
        
        if self.uses_projectiles() and tower_manager:
            if self.tower_type == "multi":
                targets_in_range = []
                for enemy in enemies:
                    if enemy.health > 0:
                        distance = math.sqrt((enemy.x - self.x) ** 2 + (enemy.y - self.y) ** 2)
                        if distance <= self.range:
                            targets_in_range.append((enemy, enemy.current_path_index))
                
                targets_in_range.sort(key=lambda x: x[1], reverse=True)
                selected_targets = [t[0] for t in targets_in_range[:self.arrow_count]]
                
                for target in selected_targets:
                    tower_manager.create_projectile(self, target)
            else:
                tower_manager.create_projectile(self, self.target)
            
            return {"enemies": [], "is_decoration": False, "projectile_created": True}
        
        if hasattr(self, 'is_target_decoration') and self.is_target_decoration:
            dec_grid_x = self.target["grid_x"]
            dec_grid_y = self.target["grid_y"]
            gold_earned = game_map.attack_decoration(dec_grid_x, dec_grid_y, self.damage)
            return {"gold_earned": gold_earned, "is_decoration": True}
        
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
        
        return {"enemies": affected_enemies, "is_decoration": False}
    
    def update(self, enemies, current_time, target_decoration=None, game_map=None, targeted_enemy=None, tower_manager=None):
        self.find_target(enemies, target_decoration, game_map, targeted_enemy)
        return self.fire(enemies, current_time, target_decoration, game_map, targeted_enemy, tower_manager)
    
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
        grid_x = self.grid_x * GRID_SIZE
        grid_y = self.grid_y * GRID_SIZE
        
        shadow_rect = pygame.Rect(grid_x + 4, grid_y + 4, GRID_SIZE - 8, GRID_SIZE - 8)
        pygame.draw.rect(screen, (20, 20, 20), shadow_rect, border_radius=5)
        
        base_rect = pygame.Rect(grid_x + 2, grid_y + 2, GRID_SIZE - 4, GRID_SIZE - 4)
        
        base_color = (80, 80, 80)
        base_highlight = (120, 120, 120)
        base_shadow = (50, 50, 50)
        
        pygame.draw.rect(screen, base_color, base_rect, border_radius=5)
        
        pygame.draw.rect(screen, base_highlight, 
                        (grid_x + 2, grid_y + 2, GRID_SIZE - 4, 4))
        pygame.draw.rect(screen, base_highlight, 
                        (grid_x + 2, grid_y + 2, 4, GRID_SIZE - 4))
        
        pygame.draw.rect(screen, base_shadow, 
                        (grid_x + 2, grid_y + GRID_SIZE - 6, GRID_SIZE - 4, 4))
        pygame.draw.rect(screen, base_shadow, 
                        (grid_x + GRID_SIZE - 6, grid_y + 2, 4, GRID_SIZE - 4))
        
        inner_rect = pygame.Rect(grid_x + 4, grid_y + 4, GRID_SIZE - 8, GRID_SIZE - 8)
        pygame.draw.rect(screen, (60, 60, 60), inner_rect)
        
        self.draw_icon(screen)
        
        if self.element:
            element_color = ELEMENT_COLORS.get(self.element, WHITE)
            pygame.draw.rect(screen, element_color,
                            (grid_x + 2, grid_y + 2, GRID_SIZE - 4, GRID_SIZE - 4), 2, border_radius=5)
        
        if self.level > 1:
            level_border_color = self.color
            if self.level >= 3:
                level_border_color = GOLD
            if self.level >= 5:
                level_border_color = (255, 50, 50)
            
            border_offset = (self.level - 1) * 2
            pygame.draw.rect(screen, level_border_color,
                            (grid_x + 2 - border_offset, 
                             grid_y + 2 - border_offset,
                             GRID_SIZE - 4 + border_offset * 2, 
                             GRID_SIZE - 4 + border_offset * 2), 2, border_radius=5)
        
        if self.level >= 3:
            center_x = grid_x + GRID_SIZE // 2
            center_y = grid_y + GRID_SIZE // 2
            star_count = self.level - 2
            
            for i in range(star_count):
                star_x = center_x - (star_count - 1) * 6 + i * 12
                star_y = grid_y + GRID_SIZE - 6
                
                pygame.draw.circle(screen, (0, 0, 0, 100), (star_x + 1, star_y + 1), 5)
                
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
            level_bg = pygame.Rect(grid_x, grid_y, 20, 20)
            
            pygame.draw.rect(screen, (20, 20, 20), level_bg, border_radius=3)
            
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
                            (grid_x, grid_y, GRID_SIZE, GRID_SIZE), 4, border_radius=5)
            
            pygame.draw.circle(screen, YELLOW, (self.x, self.y), self.range, 3)
            pygame.draw.circle(screen, (255, 255, 0, 100), (self.x, self.y), self.range, 1)
        
        if self.target and not self.uses_projectiles():
            if hasattr(self, 'is_target_decoration') and self.is_target_decoration:
                if not self.target.get("destroyed", False) and self.target.get("health", 0) > 0:
                    target_x = self.target["grid_x"] * GRID_SIZE + GRID_SIZE // 2
                    target_y = self.target["grid_y"] * GRID_SIZE + GRID_SIZE // 2
                    self.draw_attack_effect(screen, self.x, self.y, target_x, target_y)
            elif hasattr(self.target, 'health') and self.target.health > 0:
                target_x = int(self.target.x)
                target_y = int(self.target.y)
                self.draw_attack_effect(screen, self.x, self.y, target_x, target_y)
    
    def draw_attack_effect(self, screen, start_x, start_y, end_x, end_y):
        current_time = pygame.time.get_ticks()
        
        if self.tower_type == "arrow":
            angle = math.atan2(end_y - start_y, end_x - start_x)
            arrow_length = 15
            arrow_head_size = 8
            
            mid_x = (start_x + end_x) // 2
            mid_y = (start_y + end_y) // 2
            
            pygame.draw.line(screen, BROWN, (start_x, start_y), (end_x, end_y), 3)
            
            arrow_tip_x = end_x
            arrow_tip_y = end_y
            
            left_x = arrow_tip_x - arrow_head_size * math.cos(angle - 0.5)
            left_y = arrow_tip_y - arrow_head_size * math.sin(angle - 0.5)
            right_x = arrow_tip_x - arrow_head_size * math.cos(angle + 0.5)
            right_y = arrow_tip_y - arrow_head_size * math.sin(angle + 0.5)
            
            pygame.draw.polygon(screen, (180, 100, 50), [
                (arrow_tip_x, arrow_tip_y),
                (left_x, left_y),
                (right_x, right_y)
            ])
            
            pygame.draw.polygon(screen, WHITE, [
                (start_x, start_y),
                (start_x - 6 * math.cos(angle - 1.0), start_y - 6 * math.sin(angle - 1.0)),
                (start_x - 6 * math.cos(angle + 1.0), start_y - 6 * math.sin(angle + 1.0))
            ])
        
        elif self.tower_type == "fire":
            flame_count = 5
            for i in range(flame_count):
                t = (i + 0.5) / flame_count
                x = int(start_x + (end_x - start_x) * t)
                y = int(start_y + (end_y - start_y) * t)
                
                offset = math.sin(current_time / 100 + i) * 3
                flame_size = 8 - i
                
                pygame.draw.circle(screen, RED, (x + int(offset), y), flame_size)
                pygame.draw.circle(screen, ORANGE, (x + int(offset), y), flame_size - 2)
                pygame.draw.circle(screen, YELLOW, (x + int(offset), y), flame_size - 4)
        
        elif self.tower_type == "water":
            wave_offset = math.sin(current_time / 200) * 2
            pygame.draw.line(screen, BLUE, (start_x, start_y), (end_x, end_y), 4)
            
            drop_count = 4
            for i in range(drop_count):
                t = (i + 1) / (drop_count + 1)
                x = int(start_x + (end_x - start_x) * t + wave_offset)
                y = int(start_y + (end_y - start_y) * t)
                pygame.draw.circle(screen, (100, 200, 255), (x, y), 4)
                pygame.draw.circle(screen, (150, 220, 255), (x, y), 2)
        
        elif self.tower_type == "earth":
            rock_count = 3
            for i in range(rock_count):
                t = (i + 0.5) / rock_count
                x = int(start_x + (end_x - start_x) * t)
                y = int(start_y + (end_y - start_y) * t)
                
                rock_size = 6
                pygame.draw.rect(screen, BROWN, 
                               (x - rock_size, y - rock_size, rock_size * 2, rock_size * 2))
                pygame.draw.rect(screen, (101, 67, 33),
                               (x - rock_size + 1, y - rock_size + 1, rock_size * 2 - 2, rock_size * 2 - 2))
        
        elif self.tower_type == "air":
            lightning_segments = 8
            points = [(start_x, start_y)]
            
            for i in range(1, lightning_segments):
                t = i / lightning_segments
                base_x = start_x + (end_x - start_x) * t
                base_y = start_y + (end_y - start_y) * t
                offset = math.sin(current_time / 50 + i * 2) * 8
                points.append((int(base_x + offset), int(base_y)))
            
            points.append((end_x, end_y))
            
            pygame.draw.lines(screen, CYAN, False, points, 3)
            pygame.draw.lines(screen, YELLOW, False, points, 1)
            
            spark_positions = [2, 4, 6]
            for idx in spark_positions:
                if idx < len(points):
                    pygame.draw.circle(screen, YELLOW, points[idx], 3)
        
        elif self.tower_type == "laser":
            pulse_size = math.sin(current_time / 100) * 2 + 4
            pygame.draw.line(screen, RED, (start_x, start_y), (end_x, end_y), int(pulse_size))
            pygame.draw.line(screen, (255, 100, 100), (start_x, start_y), (end_x, end_y), int(pulse_size - 2))
            pygame.draw.circle(screen, (255, 50, 50), (end_x, end_y), 6)
            pygame.draw.circle(screen, YELLOW, (end_x, end_y), 3)
        
        elif self.tower_type == "poison":
            drop_count = 5
            for i in range(drop_count):
                t = (i + 0.5) / drop_count
                x = int(start_x + (end_x - start_x) * t)
                y = int(start_y + (end_y - start_y) * t)
                
                float_offset = math.sin(current_time / 150 + i) * 4
                bubble_size = 5
                
                pygame.draw.circle(screen, DARK_GREEN, (x, y + int(float_offset)), bubble_size)
                pygame.draw.circle(screen, (0, 150, 0), (x, y + int(float_offset)), bubble_size - 2)
                pygame.draw.circle(screen, (50, 200, 50), (x + 2, y + int(float_offset) - 2), 2)
        
        elif self.tower_type == "multi":
            base_angle = math.atan2(end_y - start_y, end_x - start_x)
            angles = [base_angle - 0.3, base_angle, base_angle + 0.3]
            
            for angle in angles:
                arrow_length = 20
                arrow_x = start_x + arrow_length * math.cos(angle)
                arrow_y = start_y + arrow_length * math.sin(angle)
                
                pygame.draw.line(screen, GOLD, (start_x, start_y), (end_x, end_y), 2)
                
                arrow_tip_x = end_x
                arrow_tip_y = end_y
                arrow_head_size = 5
                
                left_x = arrow_tip_x - arrow_head_size * math.cos(angle - 0.5)
                left_y = arrow_tip_y - arrow_head_size * math.sin(angle - 0.5)
                right_x = arrow_tip_x - arrow_head_size * math.cos(angle + 0.5)
                right_y = arrow_tip_y - arrow_head_size * math.sin(angle + 0.5)
                
                pygame.draw.polygon(screen, (200, 170, 0), [
                    (arrow_tip_x, arrow_tip_y),
                    (left_x, left_y),
                    (right_x, right_y)
                ])
        
        elif self.tower_type == "ice":
            ice_pulse = math.sin(current_time / 200) * 2
            pygame.draw.line(screen, (100, 200, 255), (start_x, start_y), (end_x, end_y), 4 + int(ice_pulse))
            pygame.draw.line(screen, WHITE, (start_x, start_y), (end_x, end_y), 2)
            
            crystal_positions = [0.25, 0.5, 0.75]
            for t in crystal_positions:
                x = int(start_x + (end_x - start_x) * t)
                y = int(start_y + (end_y - start_y) * t)
                
                size = 5
                pygame.draw.polygon(screen, (200, 240, 255), [
                    (x, y - size),
                    (x + size, y),
                    (x, y + size),
                    (x - size, y)
                ])
                pygame.draw.circle(screen, WHITE, (x, y), 2)
        
        elif self.tower_type == "sun":
            ray_count = 8
            for i in range(ray_count):
                angle = math.radians(i * 45 + current_time / 50)
                ray_length = 15
                
                mid_x = (start_x + end_x) // 2
                mid_y = (start_y + end_y) // 2
                
                pygame.draw.line(screen, YELLOW, (start_x, start_y), (end_x, end_y), 5)
                pygame.draw.line(screen, ORANGE, (start_x, start_y), (end_x, end_y), 3)
                
                ray_start_x = start_x + ray_length * math.cos(angle)
                ray_start_y = start_y + ray_length * math.sin(angle)
                ray_end_x = start_x + (ray_length + 8) * math.cos(angle)
                ray_end_y = start_y + (ray_length + 8) * math.sin(angle)
                
                pygame.draw.line(screen, YELLOW, (int(ray_start_x), int(ray_start_y)), 
                               (int(ray_end_x), int(ray_end_y)), 2)
            
            pygame.draw.circle(screen, ORANGE, (start_x, start_y), 12)
            pygame.draw.circle(screen, YELLOW, (start_x, start_y), 8)
            pygame.draw.circle(screen, WHITE, (start_x, start_y), 4)
        
        elif self.tower_type == "crystal":
            pulse = math.sin(current_time / 150) * 3
            pygame.draw.line(screen, PURPLE, (start_x, start_y), (end_x, end_y), 4 + int(pulse))
            pygame.draw.line(screen, (200, 100, 255), (start_x, start_y), (end_x, end_y), 2)
            
            sparkles = [0.3, 0.5, 0.7]
            for t in sparkles:
                x = int(start_x + (end_x - start_x) * t)
                y = int(start_y + (end_y - start_y) * t)
                sparkle_offset = math.sin(current_time / 100 + t * 10) * 4
                pygame.draw.circle(screen, WHITE, (x + int(sparkle_offset), y), 3)
        
        elif self.tower_type == "cannon":
            angle = math.atan2(end_y - start_y, end_x - start_x)
            pygame.draw.line(screen, DARK_GRAY, (start_x, start_y), (end_x, end_y), 6)
            
            ball_t = 0.7
            ball_x = int(start_x + (end_x - start_x) * ball_t)
            ball_y = int(start_y + (end_y - start_y) * ball_t)
            
            ball_size = 8
            pygame.draw.circle(screen, BLACK, (ball_x, ball_y), ball_size)
            pygame.draw.circle(screen, (80, 80, 80), (ball_x, ball_y), ball_size - 2)
            
            smoke_positions = [0.1, 0.25, 0.4]
            for t in smoke_positions:
                smoke_x = int(start_x + (ball_x - start_x) * t)
                smoke_y = int(start_y + (ball_y - start_y) * t)
                smoke_size = int(4 * t + 2)
                pygame.draw.circle(screen, GRAY, (smoke_x, smoke_y), smoke_size)
                pygame.draw.circle(screen, (150, 150, 150), (smoke_x, smoke_y), smoke_size - 1)
        
        else:
            pygame.draw.line(screen, self.color, (start_x, start_y), (end_x, end_y), 3)


class TowerManager:
    def __init__(self, game_map):
        self.game_map = game_map
        self.towers = []
        self.tower_grid = {}
        self.projectiles = []
    
    def create_projectile(self, tower, target):
        projectile = Projectile(
            tower.x,
            tower.y,
            target,
            tower.damage,
            tower.element,
            tower.tower_type,
            tower.slow_effect,
            tower.slow_duration,
            tower.poison_damage,
            tower.poison_duration,
            tower.splash_radius,
            tower.splash_damage
        )
        self.projectiles.append(projectile)
    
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
    
    def update(self, enemies, current_time, target_decoration=None, game_map=None, targeted_enemy=None):
        total_gold_earned = 0
        for tower in self.towers:
            result = tower.update(enemies, current_time, target_decoration, game_map, targeted_enemy, self)
            if isinstance(result, dict) and result.get("is_decoration"):
                total_gold_earned += result.get("gold_earned", 0)
        
        for projectile in self.projectiles[:]:
            result = projectile.update(current_time)
            if result and isinstance(result, dict):
                if result.get("is_decoration") and game_map:
                    if projectile.target:
                        dec_grid_x = projectile.target.get("grid_x")
                        dec_grid_y = projectile.target.get("grid_y")
                        if dec_grid_x is not None and dec_grid_y is not None:
                            gold_earned = game_map.attack_decoration(dec_grid_x, dec_grid_y, projectile.damage)
                            total_gold_earned += gold_earned
            
            if not projectile.active:
                self.projectiles.remove(projectile)
        
        return total_gold_earned
    
    def draw(self, screen):
        for tower in self.towers:
            tower.draw(screen)
        
        for projectile in self.projectiles:
            projectile.draw(screen)
