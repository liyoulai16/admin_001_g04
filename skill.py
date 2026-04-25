import pygame
import math
import random
from config import *


class Meteor:
    def __init__(self, target_x, target_y, damage, start_time):
        self.target_x = target_x
        self.target_y = target_y
        self.damage = damage
        self.start_time = start_time
        
        self.start_offset_x = random.randint(-100, 100)
        self.start_offset_y = random.randint(-300, -150)
        
        self.start_x = target_x + self.start_offset_x
        self.start_y = target_y + self.start_offset_y
        
        self.x = self.start_x
        self.y = self.start_y
        
        self.speed = 12.0
        self.angle = math.atan2(target_y - self.start_y, target_x - self.start_x)
        
        self.active = True
        self.exploded = False
        self.explosion_time = 0
        self.explosion_duration = 500
        
        self.trail = []
        self.trail_max_length = 15
        
        self.flame_rotation = random.random() * math.pi * 2
        self.size = 18
    
    def update(self, current_time):
        if not self.active:
            return False
        
        if self.exploded:
            if current_time - self.explosion_time >= self.explosion_duration:
                self.active = False
            return False
        
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.trail_max_length:
            self.trail.pop(0)
        
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < self.speed:
            self.exploded = True
            self.explosion_time = current_time
            return True
        
        self.x += (dx / distance) * self.speed
        self.y += (dy / distance) * self.speed
        
        return False
    
    def draw(self, screen):
        if not self.active:
            return
        
        current_time = pygame.time.get_ticks()
        
        if self.exploded:
            explosion_progress = (current_time - self.explosion_time) / self.explosion_duration
            explosion_progress = max(0.0, min(1.0, explosion_progress))
            explosion_radius = int(40 + explosion_progress * 60)
            explosion_alpha = int(255 * (1 - explosion_progress))
            explosion_alpha = max(0, min(255, explosion_alpha))
            
            if explosion_alpha <= 0 or explosion_radius <= 0:
                return
            
            explosion_surf = pygame.Surface((explosion_radius * 2 + 20, explosion_radius * 2 + 20), pygame.SRCALPHA)
            
            for layer in range(5, 0, -1):
                layer_radius = int(explosion_radius * (layer / 5))
                layer_alpha = int(explosion_alpha * (layer / 5))
                layer_alpha = max(0, min(255, layer_alpha))
                
                if layer_radius <= 0:
                    continue
                
                if layer == 5:
                    color = (255, 100, 0)
                elif layer == 4:
                    color = (255, 150, 0)
                elif layer == 3:
                    color = ORANGE
                elif layer == 2:
                    color = YELLOW
                else:
                    color = WHITE
                
                pygame.draw.circle(explosion_surf, color + (layer_alpha,), 
                                 (explosion_radius + 10, explosion_radius + 10), layer_radius)
            
            spark_alpha = max(0, min(255, explosion_alpha))
            for i in range(8):
                angle = i * math.pi / 4 + explosion_progress * math.pi
                spark_dist = explosion_radius * 0.7
                spark_x = int(explosion_radius + 10 + math.cos(angle) * spark_dist)
                spark_y = int(explosion_radius + 10 + math.sin(angle) * spark_dist)
                spark_size = int(4 * (1 - explosion_progress))
                
                if spark_size > 0:
                    pygame.draw.circle(explosion_surf, YELLOW + (spark_alpha,), 
                                     (spark_x, spark_y), spark_size)
            
            screen.blit(explosion_surf, (self.target_x - explosion_radius - 10, self.target_y - explosion_radius - 10))
            return
        
        trail_length = len(self.trail)
        if trail_length > 0:
            for i, (tx, ty) in enumerate(self.trail):
                alpha = int(30 + (i / trail_length) * 80)
                alpha = max(0, min(255, alpha))
                trail_size = int(3 + (i / trail_length) * 8)
                
                if trail_size <= 0:
                    continue
                
                trail_surf = pygame.Surface((trail_size * 2 + 4, trail_size * 2 + 4), pygame.SRCALPHA)
                
                pygame.draw.circle(trail_surf, (255, 100, 0) + (alpha,), 
                                 (trail_size + 2, trail_size + 2), trail_size)
                
                inner_alpha = max(0, min(255, alpha + 30))
                inner_size = trail_size // 2
                if inner_size > 0:
                    pygame.draw.circle(trail_surf, (255, 150, 50) + (inner_alpha,), 
                                     (trail_size + 2, trail_size + 2), inner_size)
                
                screen.blit(trail_surf, (tx - trail_size - 2, ty - trail_size - 2))
        
        meteor_surf = pygame.Surface((self.size * 4 + 20, self.size * 4 + 20), pygame.SRCALPHA)
        center_x = self.size * 2 + 10
        center_y = self.size * 2 + 10
        
        for glow_layer in range(4, 0, -1):
            glow_radius = self.size + glow_layer * 5
            glow_alpha = 15 + glow_layer * 10
            
            pygame.draw.circle(meteor_surf, (255, 100, 0) + (glow_alpha,), 
                             (center_x, center_y), glow_radius)
        
        body_layers = 4
        for layer in range(body_layers, 0, -1):
            layer_radius = int(self.size * (layer / body_layers))
            
            if layer == 4:
                color = (180, 50, 0)
            elif layer == 3:
                color = (220, 80, 0)
            elif layer == 2:
                color = ORANGE
            else:
                color = YELLOW
            
            pygame.draw.circle(meteor_surf, color, (center_x, center_y), layer_radius)
        
        pygame.draw.circle(meteor_surf, WHITE, 
                         (center_x - layer_radius // 3, center_y - layer_radius // 3), 
                         layer_radius // 3)
        
        flame_angles = [0, math.pi / 2, math.pi, math.pi * 1.5]
        for i, angle in enumerate(flame_angles):
            flame_length = self.size + int(math.sin(current_time / 100 + i) * 3)
            flame_x = int(center_x + math.cos(angle + self.flame_rotation) * flame_length)
            flame_y = int(center_y + math.sin(angle + self.flame_rotation) * flame_length)
            flame_size = self.size // 2
            
            pygame.draw.circle(meteor_surf, (255, 150, 0), (flame_x, flame_y), flame_size)
            pygame.draw.circle(meteor_surf, YELLOW, (flame_x, flame_y), flame_size // 2)
        
        screen.blit(meteor_surf, (self.x - self.size * 2 - 10, self.y - self.size * 2 - 10))


class SkillManager:
    def __init__(self):
        self.cooldowns = {}
        self.cooldown_remaining = {}
        self.active_effects = []
        self.meteors = []
        self.is_paused = False
        self.pause_time = 0
        self.in_battle_wave = False
    
    def use_skill(self, skill_type, current_time, gold, game):
        config = SKILLS.get(skill_type)
        if not config:
            return False
        
        if not self.in_battle_wave:
            return False
        
        if skill_type in self.cooldowns:
            if current_time < self.cooldowns[skill_type]:
                return False
        
        if gold < config["cost"]:
            return False
        
        game.gold -= config["cost"]
        self.cooldowns[skill_type] = current_time + config["cooldown"]
        self.cooldown_remaining[skill_type] = config["cooldown"]
        
        self.activate_skill(skill_type, current_time, game)
        
        return True
    
    def pause_cooldowns(self, current_time):
        if self.is_paused:
            return
        self.is_paused = True
        self.pause_time = current_time
        
        for skill_type in self.cooldowns:
            remaining = self.cooldowns[skill_type] - current_time
            if remaining > 0:
                self.cooldown_remaining[skill_type] = remaining
            else:
                self.cooldown_remaining[skill_type] = 0
    
    def resume_cooldowns(self, current_time):
        if not self.is_paused:
            return
        self.is_paused = False
        
        for skill_type in self.cooldown_remaining:
            remaining = self.cooldown_remaining.get(skill_type, 0)
            if remaining > 0:
                self.cooldowns[skill_type] = current_time + remaining
    
    def set_battle_wave(self, in_wave, current_time=0):
        if in_wave and not self.in_battle_wave:
            self.in_battle_wave = True
            for skill_type in list(self.cooldown_remaining.keys()):
                remaining = self.cooldown_remaining.get(skill_type, 0)
                if remaining > 0:
                    self.cooldowns[skill_type] = current_time + remaining
        elif not in_wave and self.in_battle_wave:
            self.in_battle_wave = False
            for skill_type in list(self.cooldowns.keys()):
                remaining = self.cooldowns[skill_type] - current_time
                if remaining > 0:
                    self.cooldown_remaining[skill_type] = remaining
                else:
                    self.cooldown_remaining[skill_type] = 0
    
    def activate_skill(self, skill_type, current_time, game):
        if skill_type == "freeze":
            self.active_effects.append({
                "type": "freeze",
                "end_time": current_time + SKILLS["freeze"]["duration"],
                "slow_amount": 0.01
            })
        elif skill_type == "meteor":
            self.create_meteor_shower(current_time, game)
        elif skill_type == "gold_rush":
            game.gold += SKILLS["gold_rush"]["gold_bonus"]
    
    def create_meteor_shower(self, current_time, game):
        enemies = game.enemy_spawner.enemies
        
        if not enemies:
            meteor_count = 8
            for _ in range(meteor_count):
                target_x = random.randint(50, SCREEN_WIDTH - 50)
                target_y = random.randint(50, SCREEN_HEIGHT - UI_HEIGHT - 50)
                meteor = Meteor(target_x, target_y, 0, current_time)
                self.meteors.append(meteor)
            return
        
        meteor_config = SKILLS["meteor"]
        damage = meteor_config["damage"]
        
        for enemy in enemies:
            meteor_count = 1 + random.randint(0, 2)
            
            for i in range(meteor_count):
                offset_x = random.randint(-30, 30) if i > 0 else 0
                offset_y = random.randint(-30, 30) if i > 0 else 0
                
                meteor = Meteor(
                    enemy.x + offset_x, 
                    enemy.y + offset_y, 
                    damage if i == 0 else int(damage * 0.3),
                    current_time
                )
                self.meteors.append(meteor)
        
        extra_meteors = 5 + random.randint(0, 3)
        for _ in range(extra_meteors):
            target_x = random.randint(50, SCREEN_WIDTH - 50)
            target_y = random.randint(50, SCREEN_HEIGHT - UI_HEIGHT - 50)
            meteor = Meteor(target_x, target_y, 0, current_time)
            self.meteors.append(meteor)
    
    def get_cooldown_remaining(self, skill_type, current_time):
        if self.is_paused or not self.in_battle_wave:
            return max(0, self.cooldown_remaining.get(skill_type, 0))
        
        if skill_type in self.cooldowns:
            remaining = self.cooldowns[skill_type] - current_time
            return max(0, remaining)
        return 0
    
    def update(self, current_time, enemies):
        for effect in self.active_effects[:]:
            if current_time >= effect["end_time"]:
                self.active_effects.remove(effect)
                continue
            
            if effect["type"] == "freeze":
                for enemy in enemies:
                    enemy.apply_slow(effect["slow_amount"], 100, current_time)
        
        for meteor in self.meteors[:]:
            hit_enemy = meteor.update(current_time)
            
            if hit_enemy and meteor.damage > 0:
                for enemy in enemies:
                    distance = math.sqrt((enemy.x - meteor.target_x) ** 2 + (enemy.y - meteor.target_y) ** 2)
                    if distance <= SKILLS["meteor"].get("radius", 100):
                        enemy.take_damage(meteor.damage)
            
            if not meteor.active:
                self.meteors.remove(meteor)
    
    def draw_meteors(self, screen):
        for meteor in self.meteors:
            meteor.draw(screen)
