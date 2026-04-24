import pygame
import math
from config import *


def get_chinese_font(size):
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/simkai.ttf",
    ]
    
    for path in font_paths:
        try:
            return pygame.font.Font(path, size)
        except:
            continue
    
    try:
        return pygame.font.SysFont("simhei", size)
    except:
        pass
    
    try:
        return pygame.font.SysFont("microsoftyahei", size)
    except:
        pass
    
    return pygame.font.Font(None, size)


class UI:
    def __init__(self, game):
        self.game = game
        self.font = get_chinese_font(32)
        self.small_font = get_chinese_font(24)
        self.tiny_font = get_chinese_font(18)
        
        self.tower_buttons = []
        self.skill_buttons = []
        self.trap_buttons = []
        self.setup_buttons()
    
    def setup_buttons(self):
        btn_width = 55
        btn_height = 55
        btn_spacing = 8
        
        ui_start_y = SCREEN_HEIGHT - UI_HEIGHT
        hud_height = 35
        content_start_y = ui_start_y + hud_height + 5
        
        towers_per_row = 7
        tower_list = list(TOWER_TYPES.items())
        for i, (tower_type, config) in enumerate(tower_list):
            row = i // towers_per_row
            col = i % towers_per_row
            x = 10 + col * (btn_width + btn_spacing)
            y = content_start_y + row * (btn_height + btn_spacing)
            btn_rect = pygame.Rect(x, y, btn_width, btn_height)
            self.tower_buttons.append({
                "rect": btn_rect,
                "type": tower_type,
                "config": config
            })
        
        skill_btn_width = 80
        skill_start_x = 10 + towers_per_row * (btn_width + btn_spacing) + 20
        for i, (skill_type, config) in enumerate(SKILLS.items()):
            x = skill_start_x + i * (skill_btn_width + btn_spacing)
            y = content_start_y
            btn_rect = pygame.Rect(x, y, skill_btn_width, btn_height)
            self.skill_buttons.append({
                "rect": btn_rect,
                "type": skill_type,
                "config": config
            })
        
        trap_start_x = skill_start_x
        for i, (trap_type, config) in enumerate(TRAP_TYPES.items()):
            x = trap_start_x + i * (skill_btn_width + btn_spacing)
            y = content_start_y + btn_height + btn_spacing
            btn_rect = pygame.Rect(x, y, skill_btn_width, btn_height)
            self.trap_buttons.append({
                "rect": btn_rect,
                "type": trap_type,
                "config": config
            })
        
        control_btn_width = 120
        control_btn_height = 32
        control_spacing = 5
        control_start_x = SCREEN_WIDTH - (control_btn_width * 2 + control_spacing) - 10
        
        self.wave_button = pygame.Rect(control_start_x, content_start_y, control_btn_width, control_btn_height)
        self.pause_button = pygame.Rect(control_start_x + control_btn_width + control_spacing, content_start_y, control_btn_width, control_btn_height)
        self.speed_button = pygame.Rect(control_start_x, content_start_y + control_btn_height + control_spacing, control_btn_width, control_btn_height)
        self.menu_button = pygame.Rect(control_start_x + control_btn_width + control_spacing, content_start_y + control_btn_height + control_spacing, control_btn_width, control_btn_height)
    
    def get_unlocked_towers(self):
        if hasattr(self.game, 'current_level') and self.game.current_level in LEVELS:
            return LEVELS[self.game.current_level].get("unlocked_towers", list(TOWER_TYPES.keys()))
        return list(TOWER_TYPES.keys())
    
    def is_tower_unlocked(self, tower_type):
        unlocked_towers = self.get_unlocked_towers()
        return tower_type in unlocked_towers
    
    def draw(self, screen):
        pygame.draw.rect(screen, DARK_GRAY, (0, SCREEN_HEIGHT - UI_HEIGHT, SCREEN_WIDTH, UI_HEIGHT))
        pygame.draw.rect(screen, WHITE, (0, SCREEN_HEIGHT - UI_HEIGHT, SCREEN_WIDTH, 2))
        
        mouse_pos = pygame.mouse.get_pos()
        
        self.draw_hud(screen)
        self.draw_tower_buttons(screen, mouse_pos)
        self.draw_skill_buttons(screen, mouse_pos)
        self.draw_trap_buttons(screen, mouse_pos)
        self.draw_wave_button(screen, mouse_pos)
        
        if self.game.selected_tower:
            self.draw_tower_info(screen, self.game.selected_tower, mouse_pos)
    
    def draw_hud(self, screen):
        ui_start_y = SCREEN_HEIGHT - UI_HEIGHT
        
        pygame.draw.rect(screen, (40, 40, 50), (0, ui_start_y, SCREEN_WIDTH, 35))
        pygame.draw.rect(screen, WHITE, (0, ui_start_y, SCREEN_WIDTH, 2))
        
        hud_font = get_chinese_font(22)
        
        gold_text = hud_font.render(f"金币: {self.game.gold}", True, YELLOW)
        screen.blit(gold_text, (30, ui_start_y + 6))
        
        lives_text = hud_font.render(f"生命: {self.game.lives}", True, RED)
        screen.blit(lives_text, (180, ui_start_y + 6))
        
        max_waves = self.game.get_max_waves_for_level()
        wave_text = hud_font.render(f"波次: {self.game.wave}/{max_waves}", True, WHITE)
        screen.blit(wave_text, (330, ui_start_y + 6))
        
        level_text = hud_font.render(f"关卡: {self.game.current_level}/{MAX_LEVELS}", True, CYAN)
        screen.blit(level_text, (480, ui_start_y + 6))
        
        score_text = hud_font.render(f"得分: {self.game.score}", True, GREEN)
        screen.blit(score_text, (630, ui_start_y + 6))
        
        if self.game.game_speed == GAME_SPEEDS["double"]:
            speed_text = hud_font.render("2x速度", True, YELLOW)
            screen.blit(speed_text, (800, ui_start_y + 6))
        
        if self.game.paused:
            pause_text = self.font.render("已暂停 - 按空格键继续", True, YELLOW)
            screen.blit(pause_text, (SCREEN_WIDTH // 2 - 150, 50))
    
    def draw_tower_icon(self, screen, tower_type, rect, config):
        center_x = rect.centerx
        center_y = rect.centery
        size = min(rect.width, rect.height) - 12
        
        color = config["color"]
        
        if tower_type == "arrow":
            pygame.draw.rect(screen, color,
                           (center_x - size//2 + 4, center_y - size//4,
                            size - 8, size//2))
            pygame.draw.polygon(screen, color,
                              [(center_x + size//2 - 4, center_y - size//3),
                               (center_x + size//2 + 6, center_y),
                               (center_x + size//2 - 4, center_y + size//3)])
            pygame.draw.polygon(screen, WHITE,
                              [(center_x - size//2 + 4, center_y - size//6),
                               (center_x - size//2 + 4, center_y + size//6),
                               (center_x - size//2 - 2, center_y)])
        
        elif tower_type == "fire":
            pygame.draw.polygon(screen, color,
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
        
        elif tower_type == "water":
            pygame.draw.polygon(screen, color,
                              [(center_x, center_y - size//2 + 2),
                               (center_x - size//2 + 4, center_y + size//4),
                               (center_x, center_y + size//2 - 2),
                               (center_x + size//2 - 4, center_y + size//4)])
            pygame.draw.circle(screen, (100, 200, 255),
                             (center_x - 4, center_y), 4)
            pygame.draw.circle(screen, (150, 220, 255),
                             (center_x + 4, center_y + 4), 3)
        
        elif tower_type == "earth":
            pygame.draw.rect(screen, (101, 67, 33),
                           (center_x - size//2 + 2, center_y + size//6,
                            size - 4, size//3))
            pygame.draw.polygon(screen, color,
                              [(center_x - size//2 + 2, center_y + size//6),
                               (center_x, center_y - size//2 + 2),
                               (center_x + size//2 - 2, center_y + size//6)])
            pygame.draw.rect(screen, (80, 50, 20),
                           (center_x - size//6, center_y - size//6,
                            size//3, size//4))
        
        elif tower_type == "air":
            pygame.draw.line(screen, color,
                           (center_x - size//4, center_y - size//3),
                           (center_x + size//6, center_y - size//6), 6)
            pygame.draw.line(screen, color,
                           (center_x + size//6, center_y - size//6),
                           (center_x - size//6, center_y + size//6), 6)
            pygame.draw.line(screen, color,
                           (center_x - size//6, center_y + size//6),
                           (center_x + size//4, center_y + size//3), 6)
            pygame.draw.line(screen, YELLOW,
                           (center_x - size//6, center_y - size//6),
                           (center_x + size//10, center_y), 3)
            pygame.draw.line(screen, YELLOW,
                           (center_x - size//10, center_y + size//10),
                           (center_x + size//6, center_y + size//4), 3)
        
        elif tower_type == "laser":
            pygame.draw.rect(screen, color,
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
        
        elif tower_type == "poison":
            pygame.draw.circle(screen, color,
                             (center_x, center_y), size//2)
            pygame.draw.circle(screen, (0, 80, 0),
                             (center_x, center_y), size//3)
            pygame.draw.circle(screen, (0, 150, 0),
                             (center_x, center_y), size//4)
            for i in range(3):
                offset_y = -size//3 + i * size//4
                pygame.draw.circle(screen, (50, 200, 50),
                                 (center_x + (i-1)*size//6, center_y + offset_y), 3)
        
        elif tower_type == "multi":
            pygame.draw.rect(screen, color,
                           (center_x - size//2, center_y - size//4,
                            size, size//2))
            pygame.draw.polygon(screen, color,
                              [(center_x - size//3, center_y - size//4),
                               (center_x - size//3, center_y - size//2),
                               (center_x, center_y - size//3)])
            pygame.draw.polygon(screen, color,
                              [(center_x, center_y - size//4),
                               (center_x, center_y - size//2),
                               (center_x + size//3, center_y - size//3)])
            pygame.draw.polygon(screen, color,
                              [(center_x + size//3, center_y - size//4),
                               (center_x + size//3, center_y - size//2),
                               (center_x + size//2, center_y - size//3)])
        
        elif tower_type == "ice":
            pygame.draw.polygon(screen, color,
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
        
        elif tower_type == "sun":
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
        
        elif tower_type == "crystal":
            pygame.draw.polygon(screen, color,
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
        
        elif tower_type == "cannon":
            pygame.draw.rect(screen, color,
                           (center_x - size//3, center_y,
                            size//1.5, size//3))
            pygame.draw.circle(screen, color,
                             (center_x - size//4, center_y), size//3)
            pygame.draw.rect(screen, (80, 80, 80),
                           (center_x, center_y - size//8,
                            size//2, size//4))
            pygame.draw.circle(screen, BLACK,
                             (center_x + size//2, center_y), size//6)
            pygame.draw.rect(screen, (60, 60, 60),
                           (center_x - size//3, center_y + size//6,
                            size//1.5, size//6))
    
    def draw_skill_icon(self, screen, skill_type, rect, config):
        center_x = rect.centerx
        center_y = rect.centery
        size = min(rect.width, rect.height) - 16
        
        if skill_type == "freeze":
            pygame.draw.polygon(screen, WHITE,
                              [(center_x, center_y - size//2),
                               (center_x - size//3, center_y - size//6),
                               (center_x - size//4, center_y + size//4),
                               (center_x, center_y + size//2),
                               (center_x + size//4, center_y + size//4),
                               (center_x + size//3, center_y - size//6)])
            pygame.draw.polygon(screen, (150, 220, 255),
                              [(center_x, center_y - size//3),
                               (center_x - size//6, center_y),
                               (center_x, center_y + size//3),
                               (center_x + size//6, center_y)])
        
        elif skill_type == "meteor":
            pygame.draw.polygon(screen, ORANGE,
                              [(center_x - size//4, center_y - size//2),
                               (center_x + size//4, center_y - size//2),
                               (center_x + size//2, center_y + size//2),
                               (center_x - size//2, center_y + size//2)])
            pygame.draw.circle(screen, YELLOW,
                             (center_x, center_y), size//4)
            pygame.draw.polygon(screen, RED,
                              [(center_x - size//3, center_y + size//3),
                               (center_x, center_y + size//2),
                               (center_x + size//3, center_y + size//3)])
        
        elif skill_type == "gold_rush":
            pygame.draw.circle(screen, YELLOW,
                             (center_x, center_y), size//2)
            pygame.draw.circle(screen, (200, 180, 0),
                             (center_x, center_y), size//3)
            font = pygame.font.Font(None, size)
            text = font.render("$", True, WHITE)
            text_rect = text.get_rect(center=(center_x, center_y))
            screen.blit(text, text_rect)
    
    def draw_trap_icon(self, screen, trap_type, rect, config):
        center_x = rect.centerx
        center_y = rect.centery
        size = min(rect.width, rect.height) - 16
        
        if trap_type == "spike":
            pygame.draw.polygon(screen, GRAY,
                              [(center_x - size//2, center_y + size//2),
                               (center_x - size//4, center_y - size//2),
                               (center_x, center_y + size//4),
                               (center_x + size//4, center_y - size//2),
                               (center_x + size//2, center_y + size//2)])
            pygame.draw.line(screen, WHITE,
                           (center_x - size//3, center_y),
                           (center_x - size//6, center_y - size//3), 2)
            pygame.draw.line(screen, WHITE,
                           (center_x, center_y - size//4),
                           (center_x, center_y + size//4), 2)
            pygame.draw.line(screen, WHITE,
                           (center_x + size//3, center_y),
                           (center_x + size//6, center_y - size//3), 2)
        
        elif trap_type == "slow":
            pygame.draw.circle(screen, PURPLE,
                             (center_x, center_y), size//2)
            pygame.draw.circle(screen, (100, 0, 100),
                             (center_x, center_y), size//3)
            pygame.draw.line(screen, WHITE,
                           (center_x - size//3, center_y),
                           (center_x + size//3, center_y), 3)
            pygame.draw.line(screen, WHITE,
                           (center_x, center_y - size//3),
                           (center_x, center_y + size//3), 3)
            pygame.draw.circle(screen, WHITE,
                             (center_x, center_y), size//6)
    
    def draw_3d_button(self, screen, rect, base_color, is_hovered, is_pressed=False):
        shadow_offset = 2
        highlight_color = tuple(min(c + 40, 255) for c in base_color)
        shadow_color = tuple(max(c - 30, 0) for c in base_color)
        
        pygame.draw.rect(screen, (20, 20, 20), 
                        (rect.x + shadow_offset, rect.y + shadow_offset, rect.width, rect.height), 
                        border_radius=8)
        
        if is_hovered:
            hover_color = tuple(min(c + 20, 255) for c in base_color)
            pygame.draw.rect(screen, hover_color, rect, border_radius=8)
        else:
            pygame.draw.rect(screen, base_color, rect, border_radius=8)
        
        pygame.draw.rect(screen, highlight_color, 
                        (rect.x + 2, rect.y + 2, rect.width - 4, 3), border_radius=2)
        pygame.draw.rect(screen, highlight_color, 
                        (rect.x + 2, rect.y + 2, 3, rect.height - 4), border_radius=2)
        
        pygame.draw.rect(screen, shadow_color, 
                        (rect.x + 2, rect.y + rect.height - 5, rect.width - 4, 3), border_radius=2)
        pygame.draw.rect(screen, shadow_color, 
                        (rect.x + rect.width - 5, rect.y + 2, 3, rect.height - 4), border_radius=2)
    
    def draw_tower_buttons(self, screen, mouse_pos):
        unlocked_towers = self.get_unlocked_towers()
        
        for btn in self.tower_buttons:
            tower_type = btn["type"]
            is_unlocked = tower_type in unlocked_towers
            is_hovered = btn["rect"].collidepoint(mouse_pos)
            
            if is_unlocked:
                base_color = (60, 60, 70) if not is_hovered else (80, 80, 100)
                self.draw_3d_button(screen, btn["rect"], base_color, is_hovered)
                self.draw_tower_icon(screen, btn["type"], btn["rect"], btn["config"])
            else:
                pygame.draw.rect(screen, (40, 40, 50), btn["rect"], border_radius=8)
                pygame.draw.rect(screen, (60, 60, 70), 
                                (btn["rect"].x + 2, btn["rect"].y + 2, btn["rect"].width - 4, 2), border_radius=1)
                lock_text = self.font.render("🔒", True, GRAY)
                lock_text_rect = lock_text.get_rect(center=btn["rect"].center)
                screen.blit(lock_text, lock_text_rect)
            
            if is_hovered and is_unlocked:
                pygame.draw.rect(screen, GOLD, btn["rect"], 3, border_radius=8)
            else:
                pygame.draw.rect(screen, (80, 80, 90), btn["rect"], 2, border_radius=8)
            
            if is_unlocked and self.game.selected_tower_type == btn["type"]:
                pygame.draw.rect(screen, YELLOW, btn["rect"], 4, border_radius=8)
            
            if is_unlocked:
                cost_text = self.tiny_font.render(str(btn["config"]["cost"]) + "金", True, WHITE)
                cost_rect = cost_text.get_rect(center=(btn["rect"].centerx, btn["rect"].bottom - 8))
                screen.blit(cost_text, cost_rect)
                
                name_text = self.tiny_font.render(btn["config"]["name"], True, WHITE)
                name_rect = name_text.get_rect(center=(btn["rect"].centerx, btn["rect"].y + 8))
                screen.blit(name_text, name_rect)
            else:
                name_text = self.tiny_font.render("未解锁", True, GRAY)
                name_rect = name_text.get_rect(center=(btn["rect"].centerx, btn["rect"].y + 8))
                screen.blit(name_text, name_rect)
    
    def draw_skill_buttons(self, screen, mouse_pos):
        current_time = pygame.time.get_ticks()
        
        for btn in self.skill_buttons:
            skill_type = btn["type"]
            cooldown_remaining = self.game.skill_manager.get_cooldown_remaining(skill_type, current_time)
            config = btn["config"]
            is_hovered = btn["rect"].collidepoint(mouse_pos)
            
            if cooldown_remaining > 0:
                self.draw_3d_button(screen, btn["rect"], (80, 80, 80), is_hovered)
                self.draw_skill_icon(screen, skill_type, btn["rect"], config)
                cooldown_text = self.font.render(f"{cooldown_remaining // 1000}s", True, WHITE)
                cooldown_rect = cooldown_text.get_rect(center=btn["rect"].center)
                pygame.draw.rect(screen, (0, 0, 0, 180), cooldown_rect.inflate(10, 10))
                screen.blit(cooldown_text, cooldown_rect)
            else:
                self.draw_3d_button(screen, btn["rect"], config["color"], is_hovered)
                self.draw_skill_icon(screen, skill_type, btn["rect"], config)
                cost_text = self.tiny_font.render(str(config["cost"]) + "金", True, WHITE)
                cost_rect = cost_text.get_rect(center=(btn["rect"].centerx, btn["rect"].bottom - 8))
                screen.blit(cost_text, cost_rect)
            
            if is_hovered and cooldown_remaining <= 0:
                pygame.draw.rect(screen, GOLD, btn["rect"], 3, border_radius=8)
            else:
                pygame.draw.rect(screen, (80, 80, 90), btn["rect"], 2, border_radius=8)
            
            if cooldown_remaining <= 0:
                name_text = self.tiny_font.render(config["name"], True, WHITE)
                name_rect = name_text.get_rect(center=(btn["rect"].centerx, btn["rect"].y + 8))
                screen.blit(name_text, name_rect)
    
    def draw_trap_buttons(self, screen, mouse_pos):
        for btn in self.trap_buttons:
            color = btn["config"]["color"]
            is_hovered = btn["rect"].collidepoint(mouse_pos)
            
            self.draw_3d_button(screen, btn["rect"], color, is_hovered)
            self.draw_trap_icon(screen, btn["type"], btn["rect"], btn["config"])
            
            if is_hovered:
                pygame.draw.rect(screen, GOLD, btn["rect"], 3, border_radius=8)
            else:
                pygame.draw.rect(screen, (80, 80, 90), btn["rect"], 2, border_radius=8)
            
            if self.game.selected_trap_type == btn["type"]:
                pygame.draw.rect(screen, PURPLE, btn["rect"], 4, border_radius=8)
            
            cost_text = self.tiny_font.render(str(btn["config"]["cost"]) + "金", True, WHITE)
            cost_rect = cost_text.get_rect(center=(btn["rect"].centerx, btn["rect"].bottom - 8))
            screen.blit(cost_text, cost_rect)
            
            name_text = self.tiny_font.render(btn["config"]["name"], True, WHITE)
            name_rect = name_text.get_rect(center=(btn["rect"].centerx, btn["rect"].y + 8))
            screen.blit(name_text, name_rect)
    
    def draw_wave_button(self, screen, mouse_pos):
        control_font = get_chinese_font(16)
        
        wave_hovered = self.wave_button.collidepoint(mouse_pos)
        pause_hovered = self.pause_button.collidepoint(mouse_pos)
        speed_hovered = self.speed_button.collidepoint(mouse_pos)
        menu_hovered = self.menu_button.collidepoint(mouse_pos)
        
        if self.game.wave_in_progress:
            self.draw_3d_button(screen, self.wave_button, GRAY, wave_hovered)
            wave_text = control_font.render("波次进行中", True, WHITE)
        else:
            wave_color = GREEN if not wave_hovered else (0, 200, 0)
            self.draw_3d_button(screen, self.wave_button, wave_color, wave_hovered)
            wave_text = control_font.render("开始波次", True, WHITE)
        
        if wave_hovered:
            pygame.draw.rect(screen, GOLD, self.wave_button, 3, border_radius=6)
        else:
            pygame.draw.rect(screen, (80, 80, 90), self.wave_button, 2, border_radius=6)
        text_rect = wave_text.get_rect(center=self.wave_button.center)
        screen.blit(wave_text, text_rect)
        
        if self.game.paused:
            pause_color = YELLOW if not pause_hovered else (255, 255, 100)
            self.draw_3d_button(screen, self.pause_button, pause_color, pause_hovered)
            pause_text = control_font.render("继续", True, BLACK)
        else:
            pause_color = BLUE if not pause_hovered else (50, 50, 255)
            self.draw_3d_button(screen, self.pause_button, pause_color, pause_hovered)
            pause_text = control_font.render("暂停", True, WHITE)
        
        if pause_hovered:
            pygame.draw.rect(screen, GOLD, self.pause_button, 3, border_radius=6)
        else:
            pygame.draw.rect(screen, (80, 80, 90), self.pause_button, 2, border_radius=6)
        pause_rect = pause_text.get_rect(center=self.pause_button.center)
        screen.blit(pause_text, pause_rect)
        
        if self.game.game_speed == GAME_SPEEDS["double"]:
            speed_color = YELLOW if not speed_hovered else (255, 255, 100)
            self.draw_3d_button(screen, self.speed_button, speed_color, speed_hovered)
            speed_text = control_font.render("2倍速", True, BLACK)
        else:
            speed_color = PURPLE if not speed_hovered else (150, 0, 150)
            self.draw_3d_button(screen, self.speed_button, speed_color, speed_hovered)
            speed_text = control_font.render("1倍速", True, WHITE)
        
        if speed_hovered:
            pygame.draw.rect(screen, GOLD, self.speed_button, 3, border_radius=6)
        else:
            pygame.draw.rect(screen, (80, 80, 90), self.speed_button, 2, border_radius=6)
        speed_rect = speed_text.get_rect(center=self.speed_button.center)
        screen.blit(speed_text, speed_rect)
        
        menu_color = GRAY if not menu_hovered else (100, 100, 100)
        self.draw_3d_button(screen, self.menu_button, menu_color, menu_hovered)
        
        if menu_hovered:
            pygame.draw.rect(screen, GOLD, self.menu_button, 3, border_radius=6)
        else:
            pygame.draw.rect(screen, (80, 80, 90), self.menu_button, 2, border_radius=6)
        menu_text = control_font.render("主菜单", True, WHITE)
        menu_rect = menu_text.get_rect(center=self.menu_button.center)
        screen.blit(menu_text, menu_rect)
    
    def draw_tower_info(self, screen, tower, mouse_pos):
        info_width = 250
        info_height = 200
        info_x = SCREEN_WIDTH - info_width - 10
        info_y = 100
        
        pygame.draw.rect(screen, (50, 50, 70), (info_x, info_y, info_width, info_height), border_radius=10)
        pygame.draw.rect(screen, GOLD, (info_x, info_y, info_width, info_height), 2, border_radius=10)
        
        name_text = self.font.render(f"{tower.name} Lv.{tower.level}", True, WHITE)
        screen.blit(name_text, (info_x + 10, info_y + 10))
        
        damage_text = self.small_font.render(f"伤害: {tower.damage}", True, WHITE)
        screen.blit(damage_text, (info_x + 10, info_y + 50))
        
        range_text = self.small_font.render(f"范围: {tower.range}", True, WHITE)
        screen.blit(range_text, (info_x + 10, info_y + 75))
        
        if tower.element:
            element_text = self.small_font.render(f"元素: {tower.element}", True, ELEMENT_COLORS[tower.element])
            screen.blit(element_text, (info_x + 10, info_y + 100))
        
        if tower.can_upgrade():
            upgrade_btn = pygame.Rect(info_x + 10, info_y + 120, 100, 30)
            upgrade_hovered = upgrade_btn.collidepoint(mouse_pos)
            
            if upgrade_hovered:
                pygame.draw.rect(screen, (0, 200, 0), upgrade_btn, border_radius=5)
            else:
                pygame.draw.rect(screen, GREEN, upgrade_btn, border_radius=5)
            
            if upgrade_hovered:
                pygame.draw.rect(screen, GOLD, upgrade_btn, 2, border_radius=5)
            else:
                pygame.draw.rect(screen, WHITE, upgrade_btn, 2, border_radius=5)
            
            upgrade_text = self.small_font.render(f"升级 ({tower.get_upgrade_cost()}金)", True, WHITE)
            screen.blit(upgrade_text, (info_x + 15, info_y + 125))
            self.upgrade_button = upgrade_btn
        else:
            max_text = self.small_font.render("已满级", True, YELLOW)
            screen.blit(max_text, (info_x + 10, info_y + 125))
            self.upgrade_button = None
        
        sell_btn = pygame.Rect(info_x + 120, info_y + 120, 100, 30)
        sell_hovered = sell_btn.collidepoint(mouse_pos)
        
        if sell_hovered:
            pygame.draw.rect(screen, (200, 0, 0), sell_btn, border_radius=5)
        else:
            pygame.draw.rect(screen, RED, sell_btn, border_radius=5)
        
        if sell_hovered:
            pygame.draw.rect(screen, GOLD, sell_btn, 2, border_radius=5)
        else:
            pygame.draw.rect(screen, WHITE, sell_btn, 2, border_radius=5)
        
        sell_value = int(TOWER_TYPES[tower.tower_type]["cost"] * 0.5)
        sell_text = self.small_font.render(f"出售 (+{sell_value}金)", True, WHITE)
        screen.blit(sell_text, (info_x + 125, info_y + 125))
        self.sell_button = sell_btn
    
    def handle_click(self, pos):
        for btn in self.tower_buttons:
            if btn["rect"].collidepoint(pos):
                if self.is_tower_unlocked(btn["type"]) and self.game.gold >= btn["config"]["cost"]:
                    self.game.selected_tower_type = btn["type"]
                    self.game.selected_tower = None
                    self.game.selected_trap_type = None
                return
        
        current_time = pygame.time.get_ticks()
        for btn in self.skill_buttons:
            if btn["rect"].collidepoint(pos):
                self.game.skill_manager.use_skill(btn["type"], current_time, self.game.gold, self.game)
                return
        
        for btn in self.trap_buttons:
            if btn["rect"].collidepoint(pos):
                if self.game.gold >= btn["config"]["cost"]:
                    self.game.selected_trap_type = btn["type"]
                    self.game.selected_tower = None
                    self.game.selected_tower_type = None
                return
        
        if self.wave_button.collidepoint(pos):
            self.game.start_wave()
            return
        
        if self.pause_button.collidepoint(pos):
            self.game.paused = not self.game.paused
            return
        
        if self.speed_button.collidepoint(pos):
            self.game.toggle_game_speed()
            return
        
        if self.menu_button.collidepoint(pos):
            self.game.return_to_menu()
            return
        
        if self.game.selected_tower:
            if self.upgrade_button and self.upgrade_button.collidepoint(pos):
                upgrade_cost = self.game.selected_tower.get_upgrade_cost()
                if self.game.gold >= upgrade_cost:
                    if self.game.tower_manager.upgrade_tower(self.game.selected_tower):
                        self.game.gold -= upgrade_cost
                return
            
            if hasattr(self, 'sell_button') and self.sell_button.collidepoint(pos):
                self.game.gold += self.game.tower_manager.sell_tower(self.game.selected_tower)
                self.game.selected_tower = None
                return
