import pygame
import math
from config import *
from map import draw_soft_circle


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
        
        shadow_offset = 4
        shadow_surf = pygame.Surface((size * 2 + 16, size * 2 + 16), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 80), 
                          (6 + shadow_offset, 8 + shadow_offset, size * 2, size * 2))
        screen.blit(shadow_surf, (x - size - 8, y - size - 8))
        
        base_color = self.color
        shadow_color = tuple(max(int(c * SIDE_COLOR_FACTOR), 0) for c in base_color)
        highlight_color = tuple(min(int(c * HIGHLIGHT_COLOR_FACTOR), 255) for c in base_color)
        
        if self.enemy_type == "basic":
            body_layers = 4
            for layer in range(body_layers, 0, -1):
                layer_radius = int(size * (1.0 - (body_layers - layer) * 0.15))
                layer_y = y - (body_layers - layer) * 2
                
                if layer == body_layers:
                    color = shadow_color
                elif layer == body_layers - 1:
                    color = base_color
                else:
                    color = highlight_color
                
                draw_soft_circle(screen, color, (x, layer_y), layer_radius)
            
            highlight_surf = pygame.Surface((size, size // 2), pygame.SRCALPHA)
            pygame.draw.ellipse(highlight_surf, highlight_color + (60,), 
                              (0, 0, size - 2, size // 2 - 2))
            screen.blit(highlight_surf, (x - size // 2 - 1, y - size + 2))
            
            eye_shadow = pygame.Surface((size // 2 + 4, size // 4 + 4), pygame.SRCALPHA)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 50), (size // 4 + 2, size // 8 + 2), size // 5)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 50), (size // 2 + 2, size // 8 + 2), size // 5)
            screen.blit(eye_shadow, (x - size // 3 - 2, y - size // 4 - 2))
            
            pygame.draw.circle(screen, BLACK, (x - size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, BLACK, (x + size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, WHITE, (x - size // 3 + 1, y - size // 4 - 1), size // 8)
            pygame.draw.circle(screen, WHITE, (x + size // 3 + 1, y - size // 4 - 1), size // 8)
            
            mouth_surf = pygame.Surface((size, size // 2), pygame.SRCALPHA)
            pygame.draw.arc(mouth_surf, BLACK + (180,), (0, 0, size, size), 0.2, math.pi - 0.2, 3)
            screen.blit(mouth_surf, (x - size // 2, y - size // 4))
        
        elif self.enemy_type == "fast":
            float_offset = math.sin(current_time / 100) * 3
            actual_y = y + float_offset
            
            shadow_surf = pygame.Surface((size * 2 + 16, size * 2 + 16), pygame.SRCALPHA)
            pygame.draw.polygon(shadow_surf, (0, 0, 0, 60), [
                (size + 8 + shadow_offset, 8 + shadow_offset),
                (size * 2 + 8 + shadow_offset, size * 2 + 8 + shadow_offset),
                (8 + shadow_offset, size * 2 + 8 + shadow_offset)
            ])
            screen.blit(shadow_surf, (x - size - 8, actual_y - size - 8))
            
            body_layers = 3
            for layer in range(body_layers, 0, -1):
                layer_scale = 1.0 - (body_layers - layer) * 0.2
                layer_y = actual_y - (body_layers - layer) * 3
                
                if layer == body_layers:
                    color = shadow_color
                elif layer == body_layers - 1:
                    color = base_color
                else:
                    color = highlight_color
                
                points = [
                    (x, layer_y - int(size * layer_scale)),
                    (x + int(size * layer_scale), layer_y + int(size * layer_scale // 2)),
                    (x - int(size * layer_scale), layer_y + int(size * layer_scale // 2))
                ]
                pygame.draw.polygon(screen, color, points)
            
            eye_surf = pygame.Surface((size // 2, size // 2), pygame.SRCALPHA)
            pygame.draw.circle(eye_surf, BLACK + (200,), (size // 4, size // 4), size // 6)
            screen.blit(eye_surf, (x - size // 4, actual_y - size // 4))
            
            for i in range(3):
                offset = int(math.sin(current_time / 80 + i) * 4)
                trail_surf = pygame.Surface((20, 10), pygame.SRCALPHA)
                pygame.draw.ellipse(trail_surf, YELLOW + (80 - i * 20,), (0, 0, 16, 8))
                screen.blit(trail_surf, (x - size - 5 - i * 8 + offset, actual_y - 3))
        
        elif self.enemy_type == "tank":
            body_layers = 4
            for layer in range(body_layers, 0, -1):
                layer_size = int(size * (1.0 - (body_layers - layer) * 0.1))
                layer_y = y - (body_layers - layer) * 2
                
                if layer == body_layers:
                    color = (40, 40, 40)
                elif layer == body_layers - 1:
                    color = shadow_color
                elif layer == body_layers - 2:
                    color = base_color
                else:
                    color = highlight_color
                
                rect = pygame.Rect(x - layer_size, layer_y - layer_size, 
                                   layer_size * 2, layer_size * 2)
                pygame.draw.rect(screen, color, rect, border_radius=5)
            
            highlight_surf = pygame.Surface((size * 2, size), pygame.SRCALPHA)
            pygame.draw.rect(highlight_surf, highlight_color + (40,), 
                           (0, 0, size * 2, size), border_radius=3)
            screen.blit(highlight_surf, (x - size, y - size))
            
            hatch_surf = pygame.Surface((size + 4, size // 2 + 4), pygame.SRCALPHA)
            pygame.draw.rect(hatch_surf, (60, 60, 80), (2, 2, size, size // 2), border_radius=3)
            pygame.draw.rect(hatch_surf, (100, 100, 120), (4, 4, size - 4, 2), border_radius=1)
            screen.blit(hatch_surf, (x - size // 2 - 2, y - size - 8 - 2))
            
            cross_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.line(cross_surf, BLACK + (150,), (0, size), (size * 2, size), 3)
            pygame.draw.line(cross_surf, BLACK + (150,), (size, 0), (size, size * 2), 3)
            screen.blit(cross_surf, (x - size, y - size))
        
        elif self.enemy_type == "fire":
            float_offset = math.sin(current_time / 150) * 2
            actual_y = y + float_offset
            
            outer_glow_surf = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
            for glow_layer in range(3, 0, -1):
                glow_radius = int((size + 10) * glow_layer / 3)
                glow_alpha = 30 + glow_layer * 15
                pygame.draw.circle(outer_glow_surf, ORANGE + (glow_alpha,), 
                                  (size * 2, size * 2), glow_radius)
            screen.blit(outer_glow_surf, (x - size * 2, actual_y - size * 2))
            
            for i in range(6):
                angle = i * 60 + current_time / 15
                flame_length = size + int(math.sin(current_time / 100 + i) * 3)
                flame_x = int(x + math.cos(math.radians(angle)) * flame_length)
                flame_y = int(actual_y + math.sin(math.radians(angle)) * flame_length)
                flame_size = size // 3 + int(math.sin(current_time / 80 + i * 2) * 2)
                
                draw_soft_circle(screen, (255, 100, 0), (flame_x, flame_y), flame_size)
                draw_soft_circle(screen, YELLOW, (flame_x, flame_y), flame_size // 2)
            
            body_layers = 5
            for layer in range(body_layers, 0, -1):
                layer_radius = int(size * (1.0 - (body_layers - layer) * 0.12))
                layer_y = actual_y - (body_layers - layer) * 2
                
                if layer == body_layers:
                    color = (180, 50, 0)
                elif layer == body_layers - 1:
                    color = (220, 80, 0)
                elif layer == body_layers - 2:
                    color = ORANGE
                else:
                    color = YELLOW
                
                draw_soft_circle(screen, color, (x, layer_y), layer_radius)
            
            pygame.draw.circle(screen, BLACK, (x - size // 3, actual_y - size // 4), size // 5)
            pygame.draw.circle(screen, BLACK, (x + size // 3, actual_y - size // 4), size // 5)
            pygame.draw.circle(screen, (255, 50, 0), (x - size // 3 + 1, actual_y - size // 4 - 1), size // 6)
            pygame.draw.circle(screen, (255, 50, 0), (x + size // 3 + 1, actual_y - size // 4 - 1), size // 6)
        
        elif self.enemy_type == "water":
            float_offset = math.sin(current_time / 120) * 4
            actual_y = y + float_offset
            wave_offset = math.sin(current_time / 200) * 2
            
            ripple_surf = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
            for ripple in range(3):
                ripple_radius = size + ripple * 8 + int(math.sin(current_time / 200 + ripple) * 4)
                pygame.draw.circle(ripple_surf, (100, 200, 255) + (20,), 
                                  (size * 2, size * 2), ripple_radius, 2)
            screen.blit(ripple_surf, (x - size * 2, actual_y - size * 2))
            
            body_layers = 4
            for layer in range(body_layers, 0, -1):
                layer_radius = int(size * (1.0 - (body_layers - layer) * 0.15))
                layer_y = actual_y - (body_layers - layer) * 2 + wave_offset * (layer / body_layers)
                
                if layer == body_layers:
                    color = (30, 100, 180)
                elif layer == body_layers - 1:
                    color = (50, 150, 220)
                elif layer == body_layers - 2:
                    color = (100, 200, 255)
                else:
                    color = (180, 230, 255)
                
                draw_soft_circle(screen, color, (x, layer_y), layer_radius)
            
            highlight_surf = pygame.Surface((size * 2, size), pygame.SRCALPHA)
            pygame.draw.ellipse(highlight_surf, (255, 255, 255) + (40,), 
                              (0, 0, size * 2, size))
            screen.blit(highlight_surf, (x - size, actual_y - size + size // 4))
            
            for i in range(3):
                bubble_x = x - size // 2 + i * size // 2 + int(math.sin(current_time / 150 + i) * 3)
                bubble_y = actual_y - size // 2 + i * size // 4
                draw_soft_circle(screen, (200, 240, 255), (bubble_x, bubble_y), size // 5 - i)
        
        elif self.enemy_type == "earth":
            body_layers = 5
            for layer in range(body_layers, 0, -1):
                layer_size = int(size * (1.0 - (body_layers - layer) * 0.1))
                layer_y = y - (body_layers - layer) * 2
                
                if layer == body_layers:
                    color = (40, 25, 10)
                elif layer == body_layers - 1:
                    color = (60, 40, 20)
                elif layer == body_layers - 2:
                    color = base_color
                elif layer == body_layers - 3:
                    color = (120, 80, 50)
                else:
                    color = (150, 110, 80)
                
                rect = pygame.Rect(x - layer_size, layer_y - layer_size, 
                                   layer_size * 2, layer_size * 2)
                pygame.draw.rect(screen, color, rect, border_radius=4)
            
            highlight_surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.rect(highlight_surf, (180, 140, 100) + (50,), 
                           (0, 0, size, size), border_radius=3)
            screen.blit(highlight_surf, (x - size + 5, y - size + 5))
            
            for i in range(3):
                rock_x = x - size // 2 + i * size // 2
                rock_y = y + size // 2 - i * size // 4
                rock_size = size // 4 + 1
                
                draw_soft_circle(screen, (80, 50, 25), (rock_x, rock_y), rock_size)
                draw_soft_circle(screen, (120, 80, 50), (rock_x - 1, rock_y - 1), rock_size // 2)
            
            eye_shadow = pygame.Surface((size // 2 + 6, size // 4 + 6), pygame.SRCALPHA)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 60), (size // 4 + 3, size // 8 + 3), size // 5 + 1)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 60), (size // 2 + 3, size // 8 + 3), size // 5 + 1)
            screen.blit(eye_shadow, (x - size // 3 - 3, y - size // 4 - 3))
            
            pygame.draw.circle(screen, (150, 0, 0), (x - size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, (150, 0, 0), (x + size // 3, y - size // 4), size // 5)
            pygame.draw.circle(screen, RED, (x - size // 3 + 1, y - size // 4 - 1), size // 6)
            pygame.draw.circle(screen, RED, (x + size // 3 + 1, y - size // 4 - 1), size // 6)
        
        elif self.enemy_type == "air":
            float_offset = math.sin(current_time / 120) * 6
            actual_y = y + float_offset
            
            aura_surf = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
            for aura_layer in range(3):
                aura_radius = size + aura_layer * 6
                aura_alpha = 20 - aura_layer * 5
                pygame.draw.circle(aura_surf, (150, 255, 255) + (aura_alpha,), 
                                  (size * 2, size * 2), aura_radius)
            screen.blit(aura_surf, (x - size * 2, actual_y - size * 2))
            
            body_layers = 4
            for layer in range(body_layers, 0, -1):
                layer_radius = int(size * (1.0 - (body_layers - layer) * 0.15))
                layer_y = actual_y - (body_layers - layer) * 2
                
                if layer == body_layers:
                    color = (40, 120, 140)
                elif layer == body_layers - 1:
                    color = (60, 160, 180)
                elif layer == body_layers - 2:
                    color = (100, 200, 220)
                else:
                    color = (180, 240, 255)
                
                draw_soft_circle(screen, color, (x, layer_y), layer_radius)
            
            for i in range(6):
                angle = i * 60 + current_time / 25
                spark_x = int(x + math.cos(math.radians(angle)) * (size + 4))
                spark_y = int(actual_y + math.sin(math.radians(angle)) * (size + 4))
                spark_size = size // 6 + int(math.sin(current_time / 80 + i) * 2)
                
                draw_soft_circle(screen, YELLOW, (spark_x, spark_y), spark_size)
                draw_soft_circle(screen, WHITE, (spark_x, spark_y), spark_size // 2)
            
            eye_shadow = pygame.Surface((size // 2 + 4, size // 4 + 4), pygame.SRCALPHA)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 50), (size // 4 + 2, size // 8 + 2), size // 6)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 50), (size // 2 + 2, size // 8 + 2), size // 6)
            screen.blit(eye_shadow, (x - size // 4 - 2, actual_y - size // 4 - 2))
            
            pygame.draw.circle(screen, (0, 80, 100), (x - size // 4, actual_y - size // 4), size // 6)
            pygame.draw.circle(screen, (0, 80, 100), (x + size // 4, actual_y - size // 4), size // 6)
            pygame.draw.circle(screen, (0, 150, 180), (x - size // 4 + 1, actual_y - size // 4 - 1), size // 8)
            pygame.draw.circle(screen, (0, 150, 180), (x + size // 4 + 1, actual_y - size // 4 - 1), size // 8)
        
        elif self.enemy_type == "boss":
            pulse_size = size + int(math.sin(current_time / 180) * 6)
            
            outer_aura_surf = pygame.Surface((size * 6, size * 6), pygame.SRCALPHA)
            for aura_layer in range(4, 0, -1):
                aura_radius = pulse_size + 20 + aura_layer * 10
                aura_alpha = 10 + aura_layer * 5
                pygame.draw.circle(outer_aura_surf, (255, 100, 0) + (aura_alpha,), 
                                  (size * 3, size * 3), aura_radius)
            screen.blit(outer_aura_surf, (x - size * 3, y - size * 3))
            
            body_layers = 6
            for layer in range(body_layers, 0, -1):
                layer_radius = int(pulse_size * (1.0 - (body_layers - layer) * 0.12))
                layer_y = y - (body_layers - layer) * 3
                
                if layer == body_layers:
                    color = (80, 30, 0)
                elif layer == body_layers - 1:
                    color = (120, 50, 0)
                elif layer == body_layers - 2:
                    color = (180, 80, 0)
                elif layer == body_layers - 3:
                    color = (220, 100, 0)
                elif layer == body_layers - 4:
                    color = (255, 150, 0)
                else:
                    color = (255, 200, 50)
                
                draw_soft_circle(screen, color, (x, layer_y), layer_radius)
            
            horn_layers = 3
            for h_layer in range(horn_layers, 0, -1):
                horn_offset = (horn_layers - h_layer) * 2
                horn_color = (120, 40, 0) if h_layer == horn_layers else (180, 60, 0)
                
                horn_points_shadow = [
                    (x - size + 2 + horn_offset, y - size + 2 + horn_offset),
                    (x - size // 2 + 2 + horn_offset, y - size - 15 + horn_offset),
                    (x + 2 + horn_offset, y - size + 2 + horn_offset),
                    (x + size // 2 + 2 + horn_offset, y - size - 15 + horn_offset),
                    (x + size + 2 + horn_offset, y - size + 2 + horn_offset)
                ]
                if h_layer == horn_layers:
                    pygame.draw.polygon(screen, (60, 20, 0), horn_points_shadow)
                
                horn_points = [
                    (x - size, y - size),
                    (x - size // 2, y - size - 15),
                    (x, y - size),
                    (x + size // 2, y - size - 15),
                    (x + size, y - size)
                ]
                if h_layer == 1:
                    horn_color = (220, 80, 0)
                pygame.draw.polygon(screen, horn_color, horn_points)
            
            eye_shadow = pygame.Surface((size + 6, size // 3 + 6), pygame.SRCALPHA)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 80), (size // 4 + 3, size // 6 + 3), size // 4 + 2)
            pygame.draw.circle(eye_shadow, (0, 0, 0, 80), (size * 3 // 4 + 3, size // 6 + 3), size // 4 + 2)
            screen.blit(eye_shadow, (x - size // 2 - 3, y - size // 4 - 3))
            
            pygame.draw.circle(screen, (100, 0, 0), (x - size // 2, y - size // 4), size // 4 + 2)
            pygame.draw.circle(screen, (100, 0, 0), (x + size // 2, y - size // 4), size // 4 + 2)
            pygame.draw.circle(screen, RED, (x - size // 2, y - size // 4), size // 4)
            pygame.draw.circle(screen, RED, (x + size // 2, y - size // 4), size // 4)
            
            pupil_surf = pygame.Surface((size // 2, size // 4), pygame.SRCALPHA)
            pygame.draw.circle(pupil_surf, YELLOW, (size // 4, size // 8), size // 6)
            pygame.draw.circle(pupil_surf, (255, 255, 200), (size // 4 + 1, size // 8 - 1), size // 10)
            screen.blit(pupil_surf, (x - size // 2 - size // 4, y - size // 4 - size // 8))
            screen.blit(pupil_surf, (x + size // 2 - size // 4, y - size // 4 - size // 8))
            
            mouth_width = size
            mouth_height = size // 3
            mouth_shadow_surf = pygame.Surface((mouth_width + 4, mouth_height + 4), pygame.SRCALPHA)
            pygame.draw.rect(mouth_shadow_surf, (0, 0, 0, 80), 
                           (2, 2, mouth_width, mouth_height))
            screen.blit(mouth_shadow_surf, (x - mouth_width // 2 - 1, y + size // 6 - 1))
            
            pygame.draw.rect(screen, BLACK, (x - mouth_width // 2, y + size // 6, mouth_width, mouth_height))
            
            for i in range(5):
                tooth_x = x - mouth_width // 2 + i * (mouth_width // 4)
                tooth_shadow_points = [
                    (tooth_x + 2, y + size // 6 + 2),
                    (tooth_x + mouth_width // 8 + 2, y + size // 6 + 2),
                    (tooth_x + mouth_width // 16 + 2, y + size // 6 + mouth_height // 2 + 2)
                ]
                pygame.draw.polygon(screen, (150, 150, 150), tooth_shadow_points)
                
                tooth_points = [
                    (tooth_x, y + size // 6),
                    (tooth_x + mouth_width // 8, y + size // 6),
                    (tooth_x + mouth_width // 16, y + size // 6 + mouth_height // 2)
                ]
                pygame.draw.polygon(screen, WHITE, tooth_points)
                pygame.draw.polygon(screen, (220, 220, 220), 
                                  [(tooth_x + 1, y + size // 6),
                                   (tooth_x + 2, y + size // 6 + 1),
                                   (tooth_x + 1, y + size // 6 + 2)])
        
        else:
            draw_soft_circle(screen, base_color, (x, y), size)
        
        if self.element:
            element_color = ELEMENT_COLORS.get(self.element, WHITE)
            element_glow_surf = pygame.Surface((size * 2 + 16, size * 2 + 16), pygame.SRCALPHA)
            pygame.draw.circle(element_glow_surf, element_color + (30,), 
                              (size + 8, size + 8), size + 6)
            pygame.draw.circle(element_glow_surf, element_color + (50,), 
                              (size + 8, size + 8), size + 4, 3)
            screen.blit(element_glow_surf, (x - size - 8, y - size - 8))
        
        if self.slowed:
            slow_pulse = int(math.sin(current_time / 100) * 3)
            slow_glow_surf = pygame.Surface((size * 2 + 20, size * 2 + 20), pygame.SRCALPHA)
            pygame.draw.circle(slow_glow_surf, BLUE + (25,), 
                              (size + 10, size + 10), size + 8 + slow_pulse, 2)
            pygame.draw.circle(slow_glow_surf, (100, 180, 255) + (20,), 
                              (size + 10, size + 10), size + 4 + slow_pulse)
            screen.blit(slow_glow_surf, (x - size - 10, y - size - 10))
            
            ice_font = pygame.font.Font(None, size)
            ice_text = ice_font.render("❄", True, (150, 220, 255))
            ice_rect = ice_text.get_rect(center=(x, y - size - 15))
            screen.blit(ice_text, ice_rect)
        
        if self.poisoned:
            poison_pulse = int(math.sin(current_time / 150) * 4)
            poison_glow_surf = pygame.Surface((size * 2 + 28, size * 2 + 28), pygame.SRCALPHA)
            pygame.draw.circle(poison_glow_surf, DARK_GREEN + (20,), 
                              (size + 14, size + 14), size + 12 + poison_pulse, 2)
            pygame.draw.circle(poison_glow_surf, (50, 150, 50) + (15,), 
                              (size + 14, size + 14), size + 8 + poison_pulse)
            screen.blit(poison_glow_surf, (x - size - 14, y - size - 14))
            
            for i in range(3):
                bubble_x = x + int(math.sin(current_time / 200 + i * 2) * (size + 6))
                bubble_y = y - size - 12 - i * 6
                draw_soft_circle(screen, (50, 200, 50), (bubble_x, bubble_y), 3)
        
        bar_width = self.size * 2 + 12
        bar_height = 10
        bar_x = int(self.x - bar_width // 2)
        bar_y = int(self.y - self.size - 28)
        
        bar_shadow_surf = pygame.Surface((bar_width + 4, bar_height + 4), pygame.SRCALPHA)
        pygame.draw.rect(bar_shadow_surf, (0, 0, 0, 50), 
                        (2, 2, bar_width, bar_height), border_radius=4)
        screen.blit(bar_shadow_surf, (bar_x - 1, bar_y - 1))
        
        pygame.draw.rect(screen, (30, 30, 35), (bar_x, bar_y, bar_width, bar_height), border_radius=4)
        pygame.draw.rect(screen, (50, 50, 55), (bar_x + 1, bar_y + 1, bar_width - 2, bar_height - 4), border_radius=3)
        pygame.draw.rect(screen, (60, 60, 70), (bar_x + 2, bar_y + 2, bar_width - 4, 2), border_radius=2)
        
        health_ratio = self.health / self.max_health
        if health_ratio > 0.5:
            health_color = (0, 200, 0)
            health_highlight = (50, 255, 50)
            health_shadow = (0, 150, 0)
        elif health_ratio > 0.25:
            health_color = (200, 200, 0)
            health_highlight = (255, 255, 50)
            health_shadow = (150, 150, 0)
        else:
            health_color = (200, 0, 0)
            health_highlight = (255, 50, 50)
            health_shadow = (150, 0, 0)
        
        if health_ratio > 0:
            fill_width = int(bar_width * health_ratio)
            
            fill_shadow_surf = pygame.Surface((fill_width, bar_height), pygame.SRCALPHA)
            pygame.draw.rect(fill_shadow_surf, health_shadow + (100,), 
                           (0, 0, fill_width, bar_height), border_radius=3)
            screen.blit(fill_shadow_surf, (bar_x + 2, bar_y + 2))
            
            pygame.draw.rect(screen, health_color, 
                           (bar_x + 1, bar_y + 1, fill_width - 2, bar_height - 2), border_radius=3)
            pygame.draw.rect(screen, health_color, 
                           (bar_x + 1, bar_y + 1, fill_width - 2, bar_height - 4), border_radius=2)
            pygame.draw.rect(screen, health_highlight, 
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
