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
        ui_start_y = SCREEN_HEIGHT - UI_HEIGHT
        
        ui_bg_shadow = pygame.Surface((SCREEN_WIDTH, UI_HEIGHT + 8), pygame.SRCALPHA)
        pygame.draw.rect(ui_bg_shadow, (0, 0, 0, 40), 
                        (0, 4, SCREEN_WIDTH, UI_HEIGHT))
        screen.blit(ui_bg_shadow, (0, ui_start_y - 4))
        
        ui_bg_rect = pygame.Rect(0, ui_start_y, SCREEN_WIDTH, UI_HEIGHT)
        self.draw_3d_panel(screen, ui_bg_rect, (45, 45, 55), (80, 80, 90))
        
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
        
        hud_rect = pygame.Rect(0, ui_start_y, SCREEN_WIDTH, 38)
        
        hud_shadow = pygame.Surface((SCREEN_WIDTH, 40), pygame.SRCALPHA)
        pygame.draw.rect(hud_shadow, (0, 0, 0, 50), 
                        (0, 3, SCREEN_WIDTH, 37))
        screen.blit(hud_shadow, (0, ui_start_y - 1))
        
        self.draw_3d_panel(screen, hud_rect, (35, 35, 45), (70, 70, 80))
        
        hud_font = get_chinese_font(22)
        
        gold_icon_rect = pygame.Rect(20, ui_start_y + 4, 130, 30)
        self.draw_3d_panel(screen, gold_icon_rect, (50, 45, 30), (80, 70, 50))
        gold_text = hud_font.render(f"金币: {self.game.gold}", True, YELLOW)
        screen.blit(gold_text, (30, ui_start_y + 9))
        
        lives_icon_rect = pygame.Rect(180, ui_start_y + 4, 110, 30)
        self.draw_3d_panel(screen, lives_icon_rect, (50, 30, 30), (100, 50, 50))
        lives_text = hud_font.render(f"生命: {self.game.lives}", True, RED)
        screen.blit(lives_text, (190, ui_start_y + 9))
        
        max_waves = self.game.get_max_waves_for_level()
        wave_icon_rect = pygame.Rect(320, ui_start_y + 4, 140, 30)
        self.draw_3d_panel(screen, wave_icon_rect, (40, 40, 55), (70, 70, 90))
        wave_text = hud_font.render(f"波次: {self.game.wave}/{max_waves}", True, WHITE)
        screen.blit(wave_text, (330, ui_start_y + 9))
        
        level_icon_rect = pygame.Rect(490, ui_start_y + 4, 120, 30)
        self.draw_3d_panel(screen, level_icon_rect, (30, 40, 50), (50, 80, 100))
        level_text = hud_font.render(f"关卡: {self.game.current_level}/{MAX_LEVELS}", True, CYAN)
        screen.blit(level_text, (500, ui_start_y + 9))
        
        score_icon_rect = pygame.Rect(640, ui_start_y + 4, 120, 30)
        self.draw_3d_panel(screen, score_icon_rect, (30, 50, 30), (50, 100, 50))
        score_text = hud_font.render(f"得分: {self.game.score}", True, GREEN)
        screen.blit(score_text, (650, ui_start_y + 9))
        
        if self.game.game_speed != GAME_SPEEDS["normal"]:
            speed_icon_rect = pygame.Rect(800, ui_start_y + 4, 100, 30)
            if self.game.game_speed == GAME_SPEEDS["double"]:
                speed_label = "2x速度"
                speed_color = YELLOW
                bg_color = (60, 50, 20)
                border_color = (100, 80, 30)
            elif self.game.game_speed == GAME_SPEEDS["triple"]:
                speed_label = "3x速度"
                speed_color = ORANGE
                bg_color = (60, 30, 20)
                border_color = (120, 60, 40)
            else:
                speed_label = "4x速度"
                speed_color = RED
                bg_color = (60, 20, 20)
                border_color = (140, 40, 40)
            self.draw_3d_panel(screen, speed_icon_rect, bg_color, border_color)
            speed_text = hud_font.render(speed_label, True, speed_color)
            screen.blit(speed_text, (810, ui_start_y + 9))
        
        if self.game.paused:
            pause_bg_rect = pygame.Rect(SCREEN_WIDTH // 2 - 160, 40, 320, 45)
            self.draw_3d_panel(screen, pause_bg_rect, (80, 70, 20), (140, 120, 40))
            pause_text = self.font.render("已暂停 - 按空格键继续", True, YELLOW)
            screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 52))
    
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
    
    def draw_3d_panel(self, screen, rect, base_color, border_color=None):
        shadow_offset = 4
        panel_shadow_surf = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
        pygame.draw.rect(panel_shadow_surf, (0, 0, 0, 60), 
                        (4 + shadow_offset, 4 + shadow_offset, rect.width, rect.height), 
                        border_radius=8)
        screen.blit(panel_shadow_surf, (rect.x - 4, rect.y - 4))
        
        pygame.draw.rect(screen, base_color, rect, border_radius=8)
        
        highlight_color = tuple(min(c + 30, 255) for c in base_color)
        pygame.draw.rect(screen, highlight_color, 
                        (rect.x + 3, rect.y + 3, rect.width - 6, 4), border_radius=2)
        pygame.draw.rect(screen, highlight_color, 
                        (rect.x + 3, rect.y + 3, 4, rect.height - 6), border_radius=2)
        
        shadow_color = tuple(max(c - 20, 0) for c in base_color)
        pygame.draw.rect(screen, shadow_color, 
                        (rect.x + 3, rect.y + rect.height - 7, rect.width - 6, 4), border_radius=2)
        pygame.draw.rect(screen, shadow_color, 
                        (rect.x + rect.width - 7, rect.y + 3, 4, rect.height - 6), border_radius=2)
        
        if border_color:
            pygame.draw.rect(screen, border_color, rect, 2, border_radius=8)
    
    def draw_3d_button(self, screen, rect, base_color, is_hovered, is_pressed=False):
        shadow_offset = 3
        highlight_color = tuple(min(c + 50, 255) for c in base_color)
        shadow_color = tuple(max(c - 40, 0) for c in base_color)
        
        button_shadow_surf = pygame.Surface((rect.width + 6, rect.height + 6), pygame.SRCALPHA)
        pygame.draw.rect(button_shadow_surf, (0, 0, 0, 70), 
                        (3 + shadow_offset, 3 + shadow_offset, rect.width, rect.height), 
                        border_radius=8)
        screen.blit(button_shadow_surf, (rect.x - 3, rect.y - 3))
        
        if is_hovered:
            hover_color = tuple(min(c + 30, 255) for c in base_color)
            pygame.draw.rect(screen, hover_color, rect, border_radius=8)
        else:
            pygame.draw.rect(screen, base_color, rect, border_radius=8)
        
        inner_offset = 2
        inner_rect = pygame.Rect(rect.x + inner_offset, rect.y + inner_offset, 
                                 rect.width - inner_offset * 2, rect.height - inner_offset * 2)
        
        if is_pressed:
            inner_highlight = tuple(min(c + 15, 255) for c in base_color)
            pygame.draw.rect(screen, inner_highlight, inner_rect, border_radius=6)
        else:
            inner_highlight = tuple(min(c + 25, 255) for c in base_color)
            pygame.draw.rect(screen, inner_highlight, 
                           (inner_rect.x + 2, inner_rect.y + 2, inner_rect.width - 4, 3), border_radius=1)
            pygame.draw.rect(screen, inner_highlight, 
                           (inner_rect.x + 2, inner_rect.y + 2, 3, inner_rect.height - 4), border_radius=1)
        
        pygame.draw.rect(screen, highlight_color, 
                        (rect.x + 2, rect.y + 2, rect.width - 4, 4), border_radius=2)
        pygame.draw.rect(screen, highlight_color, 
                        (rect.x + 2, rect.y + 2, 4, rect.height - 4), border_radius=2)
        
        pygame.draw.rect(screen, shadow_color, 
                        (rect.x + 2, rect.y + rect.height - 6, rect.width - 4, 4), border_radius=2)
        pygame.draw.rect(screen, shadow_color, 
                        (rect.x + rect.width - 6, rect.y + 2, 4, rect.height - 4), border_radius=2)
    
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
    
    def draw_skill_cooldown_circle(self, screen, rect, cooldown_ratio, config):
        center_x = rect.centerx
        center_y = rect.centery
        radius = min(rect.width, rect.height) // 2 - 5
        
        overlay_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        
        cooldown_surf = pygame.Surface((radius * 2 + 10, radius * 2 + 10), pygame.SRCALPHA)
        cooldown_center = (radius + 5, radius + 5)
        
        angle_start = -90
        angle_end = angle_start + int(cooldown_ratio * 360)
        
        if cooldown_ratio < 1.0:
            pygame.draw.polygon(cooldown_surf, (0, 0, 0, 180), [
                cooldown_center,
                (cooldown_center[0] + radius * math.cos(math.radians(angle_start)),
                 cooldown_center[1] + radius * math.sin(math.radians(angle_start)))
            ] + [
                (cooldown_center[0] + radius * math.cos(math.radians(a)),
                 cooldown_center[1] + radius * math.sin(math.radians(a)))
                for a in range(angle_start, angle_end + 1, 5)
            ])
        
        if cooldown_ratio > 0:
            pygame.draw.arc(cooldown_surf, (255, 255, 255, 100),
                          (5, 5, radius * 2, radius * 2),
                          math.radians(angle_start), math.radians(angle_end), 3)
        
        overlay_surf.blit(cooldown_surf, 
                         (rect.width // 2 - radius - 5, 
                          rect.height // 2 - radius - 5))
        
        screen.blit(overlay_surf, (rect.x, rect.y))
    
    def draw_skill_glow(self, screen, rect, color, intensity=1.0):
        glow_surf = pygame.Surface((rect.width + 20, rect.height + 20), pygame.SRCALPHA)
        
        for layer in range(5, 0, -1):
            layer_alpha = int(15 * intensity * (layer / 5))
            layer_radius = 15 - layer * 2
            
            pygame.draw.rect(glow_surf, color + (layer_alpha,),
                           (layer_radius, layer_radius, 
                            rect.width + 20 - layer_radius * 2, 
                            rect.height + 20 - layer_radius * 2),
                           border_radius=10)
        
        screen.blit(glow_surf, (rect.x - 10, rect.y - 10))
    
    def draw_skill_buttons(self, screen, mouse_pos):
        current_time = pygame.time.get_ticks()
        
        for btn in self.skill_buttons:
            skill_type = btn["type"]
            cooldown_remaining = self.game.skill_manager.get_cooldown_remaining(skill_type, current_time)
            config = btn["config"]
            is_hovered = btn["rect"].collidepoint(mouse_pos)
            in_battle_wave = self.game.skill_manager.in_battle_wave
            
            if cooldown_remaining > 0:
                cooldown_total = config["cooldown"]
                cooldown_ratio = cooldown_remaining / cooldown_total
                
                self.draw_3d_button(screen, btn["rect"], (60, 60, 70), is_hovered)
                
                dim_overlay = pygame.Surface((btn["rect"].width, btn["rect"].height), pygame.SRCALPHA)
                pygame.draw.rect(dim_overlay, (0, 0, 0, 80), 
                               (0, 0, btn["rect"].width, btn["rect"].height), border_radius=8)
                screen.blit(dim_overlay, (btn["rect"].x, btn["rect"].y))
                
                self.draw_skill_icon(screen, skill_type, btn["rect"], config)
                
                self.draw_skill_cooldown_circle(screen, btn["rect"], cooldown_ratio, config)
                
                cooldown_seconds = cooldown_remaining // 1000
                cooldown_text = self.font.render(f"{cooldown_seconds}s", True, WHITE)
                cooldown_rect = cooldown_text.get_rect(center=btn["rect"].center)
                
                text_bg_surf = pygame.Surface((cooldown_rect.width + 16, cooldown_rect.height + 8), pygame.SRCALPHA)
                pygame.draw.rect(text_bg_surf, (0, 0, 0, 160),
                               (0, 0, cooldown_rect.width + 16, cooldown_rect.height + 8), border_radius=5)
                pygame.draw.rect(text_bg_surf, (80, 80, 100),
                               (0, 0, cooldown_rect.width + 16, cooldown_rect.height + 8), 2, border_radius=5)
                screen.blit(text_bg_surf, (cooldown_rect.x - 8, cooldown_rect.y - 4))
                
                screen.blit(cooldown_text, cooldown_rect)
                
            elif not in_battle_wave:
                self.draw_3d_button(screen, btn["rect"], (70, 70, 80), is_hovered)
                
                lock_overlay = pygame.Surface((btn["rect"].width, btn["rect"].height), pygame.SRCALPHA)
                pygame.draw.rect(lock_overlay, (50, 50, 60, 120), 
                               (0, 0, btn["rect"].width, btn["rect"].height), border_radius=8)
                screen.blit(lock_overlay, (btn["rect"].x, btn["rect"].y))
                
                self.draw_skill_icon(screen, skill_type, btn["rect"], config)
                
                lock_text = self.small_font.render("🔒", True, (150, 150, 150))
                lock_rect = lock_text.get_rect(center=btn["rect"].center)
                screen.blit(lock_text, lock_rect)
                
                locked_text = self.tiny_font.render("等待战斗", True, (180, 180, 180))
                locked_rect = locked_text.get_rect(center=(btn["rect"].centerx, btn["rect"].bottom - 8))
                screen.blit(locked_text, locked_rect)
                
            else:
                if is_hovered:
                    self.draw_skill_glow(screen, btn["rect"], config["color"], intensity=1.5)
                
                self.draw_3d_button(screen, btn["rect"], config["color"], is_hovered)
                
                if is_hovered:
                    pulse_surf = pygame.Surface((btn["rect"].width, btn["rect"].height), pygame.SRCALPHA)
                    pulse = (math.sin(pygame.time.get_ticks() / 200) + 1) / 2
                    pulse_alpha = int(40 * pulse)
                    pygame.draw.rect(pulse_surf, (255, 255, 255, pulse_alpha),
                                   (0, 0, btn["rect"].width, btn["rect"].height), border_radius=8)
                    screen.blit(pulse_surf, (btn["rect"].x, btn["rect"].y))
                
                self.draw_skill_icon(screen, skill_type, btn["rect"], config)
                
                cost_bg_rect = pygame.Rect(btn["rect"].centerx - 25, btn["rect"].bottom - 18, 50, 16)
                pygame.draw.rect(screen, (40, 40, 50, 200), cost_bg_rect, border_radius=4)
                pygame.draw.rect(screen, (100, 90, 50), cost_bg_rect, 1, border_radius=4)
                
                cost_text = self.tiny_font.render(str(config["cost"]) + "金", True, YELLOW)
                cost_rect = cost_text.get_rect(center=(btn["rect"].centerx, btn["rect"].bottom - 12))
                screen.blit(cost_text, cost_rect)
            
            if is_hovered and cooldown_remaining <= 0 and in_battle_wave:
                pygame.draw.rect(screen, GOLD, btn["rect"], 3, border_radius=8)
            elif is_hovered:
                pygame.draw.rect(screen, (120, 120, 140), btn["rect"], 2, border_radius=8)
            else:
                pygame.draw.rect(screen, (80, 80, 90), btn["rect"], 2, border_radius=8)
            
            if cooldown_remaining <= 0 and in_battle_wave:
                name_bg_rect = pygame.Rect(btn["rect"].centerx - 35, btn["rect"].y + 3, 70, 14)
                pygame.draw.rect(screen, (30, 30, 40, 180), name_bg_rect, border_radius=3)
                pygame.draw.rect(screen, (60, 60, 80), name_bg_rect, 1, border_radius=3)
                
                name_font = get_chinese_font(14)
                name_text = name_font.render(config["name"], True, WHITE)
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
        
        if self.game.game_speed == GAME_SPEEDS["normal"]:
            speed_color = PURPLE if not speed_hovered else (150, 0, 150)
            self.draw_3d_button(screen, self.speed_button, speed_color, speed_hovered)
            speed_text = control_font.render("1倍速", True, WHITE)
        elif self.game.game_speed == GAME_SPEEDS["double"]:
            speed_color = YELLOW if not speed_hovered else (255, 255, 100)
            self.draw_3d_button(screen, self.speed_button, speed_color, speed_hovered)
            speed_text = control_font.render("2倍速", True, BLACK)
        elif self.game.game_speed == GAME_SPEEDS["triple"]:
            speed_color = ORANGE if not speed_hovered else (255, 200, 100)
            self.draw_3d_button(screen, self.speed_button, speed_color, speed_hovered)
            speed_text = control_font.render("3倍速", True, BLACK)
        else:
            speed_color = RED if not speed_hovered else (255, 100, 100)
            self.draw_3d_button(screen, self.speed_button, speed_color, speed_hovered)
            speed_text = control_font.render("4倍速", True, WHITE)
        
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
        info_width = 260
        info_height = 210
        info_x = SCREEN_WIDTH - info_width - 15
        info_y = 95
        
        info_rect = pygame.Rect(info_x, info_y, info_width, info_height)
        
        info_glow = pygame.Surface((info_width + 16, info_height + 16), pygame.SRCALPHA)
        for glow_layer in range(3, 0, -1):
            glow_alpha = 15 + glow_layer * 5
            pygame.draw.rect(info_glow, (218, 165, 32) + (glow_alpha,), 
                           (8 - glow_layer, 8 - glow_layer, 
                            info_width + glow_layer * 2, info_height + glow_layer * 2), 
                           border_radius=12 + glow_layer)
        screen.blit(info_glow, (info_x - 8, info_y - 8))
        
        self.draw_3d_panel(screen, info_rect, (45, 45, 60), GOLD)
        
        inner_rect = pygame.Rect(info_x + 8, info_y + 8, info_width - 16, 35)
        self.draw_3d_panel(screen, inner_rect, (35, 35, 50), (70, 70, 90))
        
        name_text = self.font.render(f"{tower.name} Lv.{tower.level}", True, WHITE)
        screen.blit(name_text, (info_x + 15, info_y + 15))
        
        stats_rect = pygame.Rect(info_x + 8, info_y + 48, info_width - 16, 65)
        self.draw_3d_panel(screen, stats_rect, (40, 40, 55), (70, 70, 85))
        
        damage_text = self.small_font.render(f"伤害: {tower.damage}", True, WHITE)
        screen.blit(damage_text, (info_x + 15, info_y + 55))
        
        range_text = self.small_font.render(f"范围: {tower.range}", True, WHITE)
        screen.blit(range_text, (info_x + 15, info_y + 80))
        
        if tower.element:
            element_text = self.small_font.render(f"元素: {tower.element}", True, ELEMENT_COLORS[tower.element])
            screen.blit(element_text, (info_x + 15, info_y + 105))
        
        if tower.can_upgrade():
            upgrade_btn = pygame.Rect(info_x + 12, info_y + 122, 110, 38)
            upgrade_hovered = upgrade_btn.collidepoint(mouse_pos)
            
            upgrade_color = (0, 180, 0) if not upgrade_hovered else (0, 220, 0)
            self.draw_3d_button(screen, upgrade_btn, upgrade_color, upgrade_hovered)
            
            pygame.draw.rect(screen, GOLD if upgrade_hovered else (100, 100, 110), 
                            upgrade_btn, 2, border_radius=8)
            
            upgrade_text = self.small_font.render(f"升级 ({tower.get_upgrade_cost()}金)", True, WHITE)
            screen.blit(upgrade_text, (info_x + 18, info_y + 130))
            self.upgrade_button = upgrade_btn
        else:
            max_rect = pygame.Rect(info_x + 12, info_y + 122, 110, 38)
            self.draw_3d_panel(screen, max_rect, (60, 55, 30), (100, 90, 50))
            max_text = self.small_font.render("已满级", True, YELLOW)
            screen.blit(max_text, (info_x + 35, info_y + 130))
            self.upgrade_button = None
        
        sell_btn = pygame.Rect(info_x + 138, info_y + 122, 110, 38)
        sell_hovered = sell_btn.collidepoint(mouse_pos)
        
        sell_color = (180, 0, 0) if not sell_hovered else (220, 0, 0)
        self.draw_3d_button(screen, sell_btn, sell_color, sell_hovered)
        
        pygame.draw.rect(screen, GOLD if sell_hovered else (100, 100, 110), 
                        sell_btn, 2, border_radius=8)
        
        sell_value = int(TOWER_TYPES[tower.tower_type]["cost"] * 0.5)
        sell_text = self.small_font.render(f"出售 (+{sell_value}金)", True, WHITE)
        screen.blit(sell_text, (info_x + 143, info_y + 130))
        self.sell_button = sell_btn
    
    def draw_enemy_info(self, screen, enemy):
        info_width = 240
        info_height = 260
        info_x = 15
        info_y = 95
        
        info_rect = pygame.Rect(info_x, info_y, info_width, info_height)
        
        info_glow = pygame.Surface((info_width + 16, info_height + 16), pygame.SRCALPHA)
        for glow_layer in range(3, 0, -1):
            glow_alpha = 15 + glow_layer * 5
            pygame.draw.rect(info_glow, (0, 200, 255) + (glow_alpha,), 
                           (8 - glow_layer, 8 - glow_layer, 
                            info_width + glow_layer * 2, info_height + glow_layer * 2), 
                           border_radius=12 + glow_layer)
        screen.blit(info_glow, (info_x - 8, info_y - 8))
        
        self.draw_3d_panel(screen, info_rect, (35, 45, 60), CYAN)
        
        inner_rect = pygame.Rect(info_x + 8, info_y + 8, info_width - 16, 35)
        self.draw_3d_panel(screen, inner_rect, (30, 40, 55), (60, 80, 100))
        
        name_text = self.font.render(enemy.name, True, WHITE)
        screen.blit(name_text, (info_x + 15, info_y + 15))
        
        stats_rect = pygame.Rect(info_x + 8, info_y + 48, info_width - 16, 120)
        self.draw_3d_panel(screen, stats_rect, (35, 45, 55), (60, 75, 90))
        
        health_ratio = enemy.health / enemy.max_health
        health_color = ELEMENT_COLORS.get(enemy.element, WHITE) if enemy.element else WHITE
        
        health_label = self.small_font.render("生命值:", True, WHITE)
        screen.blit(health_label, (info_x + 15, info_y + 55))
        
        bar_width = info_width - 50
        bar_height = 16
        bar_x = info_x + 15
        bar_y = info_y + 78
        
        bar_bg = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
        pygame.draw.rect(screen, (30, 30, 40), bar_bg, border_radius=4)
        pygame.draw.rect(screen, (50, 50, 60), 
                        (bar_x + 1, bar_y + 1, bar_width - 2, bar_height - 2), border_radius=3)
        
        if health_ratio > 0:
            fill_width = int(bar_width * health_ratio)
            if health_ratio > 0.5:
                fill_color = (0, 200, 0)
                fill_highlight = (50, 255, 50)
            elif health_ratio > 0.25:
                fill_color = (200, 200, 0)
                fill_highlight = (255, 255, 50)
            else:
                fill_color = (200, 0, 0)
                fill_highlight = (255, 50, 50)
            
            pygame.draw.rect(screen, fill_color, 
                            (bar_x + 1, bar_y + 1, fill_width - 2, bar_height - 2), border_radius=3)
            pygame.draw.rect(screen, fill_highlight, 
                            (bar_x + 2, bar_y + 2, max(0, fill_width - 4), 2), border_radius=1)
        
        health_text = self.small_font.render(f"{int(enemy.health)}/{enemy.max_health}", True, WHITE)
        health_text_rect = health_text.get_rect(center=bar_bg.center)
        screen.blit(health_text, health_text_rect)
        
        speed_text = self.small_font.render(f"移动速度: {enemy.speed}", True, WHITE)
        screen.blit(speed_text, (info_x + 15, info_y + 100))
        
        gold_text = self.small_font.render(f"击杀奖励: {enemy.gold} 金", True, YELLOW)
        screen.blit(gold_text, (info_x + 15, info_y + 125))
        
        if enemy.element:
            element_rect = pygame.Rect(info_x + 8, info_y + 173, info_width - 16, 35)
            self.draw_3d_panel(screen, element_rect, (40, 35, 55), (70, 60, 85))
            
            element_name = {
                "fire": "火元素",
                "water": "水元素",
                "earth": "土元素",
                "air": "风元素"
            }.get(enemy.element, enemy.element)
            
            element_text = self.small_font.render(f"元素属性: {element_name}", True, ELEMENT_COLORS[enemy.element])
            screen.blit(element_text, (info_x + 15, info_y + 180))
        
        if enemy.slowed or enemy.poisoned:
            status_rect = pygame.Rect(info_x + 8, info_y + 213 if enemy.element else info_y + 173, 
                                     info_width - 16, 35)
            self.draw_3d_panel(screen, status_rect, (45, 35, 55), (75, 60, 85))
            
            status_texts = []
            if enemy.slowed:
                status_texts.append("❄ 减速中")
            if enemy.poisoned:
                status_texts.append("☠ 中毒中")
            
            status_text = self.small_font.render(" ".join(status_texts), True, (200, 200, 200))
            screen.blit(status_text, (info_x + 15, info_y + 220 if enemy.element else info_y + 180))
    
    def draw_tower_inspect_info(self, screen, tower):
        info_width = 330
        info_x = 15
        info_y = 95
        
        base_config = TOWER_TYPES.get(tower.tower_type, {})
        
        special_features = []
        if tower.tower_type == "water":
            special_features.append(f"• 减速: 减缓{int((1 - base_config.get('slow_effect', 0.5)) * 100)}%速度")
            special_features.append(f"• 持续: {base_config.get('slow_duration', 2000)}ms")
        elif tower.tower_type == "ice":
            special_features.append(f"• 强力减速: 减缓{int((1 - base_config.get('slow_effect', 0.3)) * 100)}%")
            special_features.append(f"• 持续: {base_config.get('slow_duration', 4000)}ms")
        elif tower.tower_type == "air":
            special_features.append(f"• 连锁攻击: 额外{base_config.get('chain_count', 2)}个目标")
        elif tower.tower_type == "laser":
            special_features.append("• 穿透: 直线所有敌人")
        elif tower.tower_type == "poison":
            special_features.append(f"• 中毒: {base_config.get('poison_duration', 3000)}ms持续")
            special_features.append(f"• 毒伤: 每秒{base_config.get('poison_damage', 5)}点")
        elif tower.tower_type == "multi":
            special_features.append(f"• 多重: 同时{base_config.get('arrow_count', 3)}目标")
        elif tower.tower_type == "sun":
            special_features.append(f"• 范围: 半径{base_config.get('aoe_radius', 60)}")
        elif tower.tower_type == "cannon":
            special_features.append(f"• 溅射: 半径{base_config.get('splash_radius', 50)}")
            special_features.append(f"• 比例: {int(base_config.get('splash_damage', 0.5) * 100)}%")
        elif tower.tower_type == "arrow":
            special_features.append("• 基础: 射速快，初期实用")
        elif tower.tower_type == "crystal":
            special_features.append("• 高伤: 适合高血量敌人")
        elif tower.tower_type == "fire":
            special_features.append("• 火元素: 高伤害")
        elif tower.tower_type == "earth":
            special_features.append("• 土元素: 高伤害")
        
        current_calc_y = 140
        if tower.element:
            current_calc_y += 40
        if special_features:
            current_calc_y += 35 + len(special_features) * 22
        info_height = current_calc_y + 70
        
        info_rect = pygame.Rect(info_x, info_y, info_width, info_height)
        
        info_glow = pygame.Surface((info_width + 16, info_height + 16), pygame.SRCALPHA)
        for glow_layer in range(3, 0, -1):
            glow_alpha = 15 + glow_layer * 5
            pygame.draw.rect(info_glow, tower.color + (glow_alpha,), 
                           (8 - glow_layer, 8 - glow_layer, 
                            info_width + glow_layer * 2, info_height + glow_layer * 2), 
                           border_radius=12 + glow_layer)
        screen.blit(info_glow, (info_x - 8, info_y - 8))
        
        self.draw_3d_panel(screen, info_rect, (45, 45, 60), GOLD)
        
        inner_rect = pygame.Rect(info_x + 8, info_y + 8, info_width - 16, 35)
        self.draw_3d_panel(screen, inner_rect, (35, 35, 50), (70, 70, 90))
        
        name_text = self.font.render(f"{tower.name} Lv.{tower.level}", True, WHITE)
        screen.blit(name_text, (info_x + 15, info_y + 15))
        
        stats_rect = pygame.Rect(info_x + 8, info_y + 48, info_width - 16, 85)
        self.draw_3d_panel(screen, stats_rect, (40, 40, 55), (70, 70, 85))
        
        damage_text = self.small_font.render(f"伤害: {tower.damage}", True, WHITE)
        screen.blit(damage_text, (info_x + 15, info_y + 55))
        
        range_text = self.small_font.render(f"范围: {tower.range}", True, WHITE)
        screen.blit(range_text, (info_x + 15, info_y + 80))
        
        fire_rate_text = self.small_font.render(f"攻速: {tower.fire_rate}ms", True, WHITE)
        screen.blit(fire_rate_text, (info_x + 15, info_y + 105))
        
        current_y = 138
        
        if tower.element:
            element_rect = pygame.Rect(info_x + 8, info_y + current_y, info_width - 16, 35)
            self.draw_3d_panel(screen, element_rect, (40, 35, 55), (70, 60, 85))
            
            element_name = {
                "fire": "火元素(克制土元素)",
                "water": "水元素(克制火元素)",
                "earth": "土元素(克制风元素)",
                "air": "风元素(克制水元素)"
            }.get(tower.element, tower.element)
            
            element_text = self.small_font.render(f"元素: {element_name}", True, ELEMENT_COLORS[tower.element])
            screen.blit(element_text, (info_x + 15, info_y + current_y + 7))
            current_y += 40
        
        if special_features:
            special_rect = pygame.Rect(info_x + 8, info_y + current_y, info_width - 16, 30 + len(special_features) * 22)
            self.draw_3d_panel(screen, special_rect, (50, 40, 60), (90, 70, 100))
            
            special_title = self.small_font.render("特殊能力:", True, YELLOW)
            screen.blit(special_title, (info_x + 15, info_y + current_y + 7))
            
            for i, feature in enumerate(special_features):
                feature_text = self.tiny_font.render(feature, True, (200, 200, 220))
                screen.blit(feature_text, (info_x + 25, info_y + current_y + 32 + i * 22))
            current_y += 35 + len(special_features) * 22
        
        upgrade_rect = pygame.Rect(info_x + 8, info_y + info_height - 55, info_width - 16, 45)
        self.draw_3d_panel(screen, upgrade_rect, (45, 45, 55), (70, 70, 85))
        
        sell_value = int(base_config.get("cost", 0) * 0.5)
        if tower.can_upgrade():
            upgrade_cost = tower.get_upgrade_cost()
            upgrade_text = self.small_font.render(f"升级: {upgrade_cost}金", True, GREEN)
            sell_text = self.small_font.render(f"出售: +{sell_value}金", True, YELLOW)
        else:
            upgrade_text = self.small_font.render("已达最高等级", True, YELLOW)
            sell_text = self.small_font.render(f"出售: +{sell_value}金", True, YELLOW)
        
        screen.blit(upgrade_text, (info_x + 20, info_y + info_height - 47))
        screen.blit(sell_text, (info_x + 170, info_y + info_height - 47))
    
    def draw_tower_type_inspect_info(self, screen, tower_type):
        config = TOWER_TYPES.get(tower_type, {})
        if not config:
            return
        
        info_width = 330
        info_x = 15
        info_y = 95
        
        name = config.get("name", tower_type)
        damage = config.get("damage", 0)
        tower_range = config.get("range", 100)
        fire_rate = config.get("fire_rate", 1000)
        element = config.get("element", None)
        color = config.get("color", (100, 100, 100))
        cost = config.get("cost", 0)
        
        special_features = []
        if tower_type == "water":
            special_features.append(f"• 减速: 减缓{int((1 - config.get('slow_effect', 0.5)) * 100)}%速度")
            special_features.append(f"• 持续: {config.get('slow_duration', 2000)}ms")
        elif tower_type == "ice":
            special_features.append(f"• 强力减速: 减缓{int((1 - config.get('slow_effect', 0.3)) * 100)}%")
            special_features.append(f"• 持续: {config.get('slow_duration', 4000)}ms")
        elif tower_type == "air":
            special_features.append(f"• 连锁攻击: 额外{config.get('chain_count', 2)}个目标")
        elif tower_type == "laser":
            special_features.append("• 穿透: 直线所有敌人")
        elif tower_type == "poison":
            special_features.append(f"• 中毒: {config.get('poison_duration', 3000)}ms持续")
            special_features.append(f"• 毒伤: 每秒{config.get('poison_damage', 5)}点")
        elif tower_type == "multi":
            special_features.append(f"• 多重: 同时{config.get('arrow_count', 3)}目标")
        elif tower_type == "sun":
            special_features.append(f"• 范围: 半径{config.get('aoe_radius', 60)}")
        elif tower_type == "cannon":
            special_features.append(f"• 溅射: 半径{config.get('splash_radius', 50)}")
            special_features.append(f"• 比例: {int(config.get('splash_damage', 0.5) * 100)}%")
        elif tower_type == "arrow":
            special_features.append("• 基础: 射速快，初期实用")
        elif tower_type == "crystal":
            special_features.append("• 高伤: 适合高血量敌人")
        elif tower_type == "fire":
            special_features.append("• 火元素: 高伤害")
        elif tower_type == "earth":
            special_features.append("• 土元素: 高伤害")
        
        current_calc_y = 140
        if element:
            current_calc_y += 40
        if special_features:
            current_calc_y += 35 + len(special_features) * 22
        info_height = current_calc_y + 55
        
        info_rect = pygame.Rect(info_x, info_y, info_width, info_height)
        
        info_glow = pygame.Surface((info_width + 16, info_height + 16), pygame.SRCALPHA)
        for glow_layer in range(3, 0, -1):
            glow_alpha = 15 + glow_layer * 5
            pygame.draw.rect(info_glow, color + (glow_alpha,), 
                           (8 - glow_layer, 8 - glow_layer, 
                            info_width + glow_layer * 2, info_height + glow_layer * 2), 
                           border_radius=12 + glow_layer)
        screen.blit(info_glow, (info_x - 8, info_y - 8))
        
        self.draw_3d_panel(screen, info_rect, (45, 45, 60), GOLD)
        
        inner_rect = pygame.Rect(info_x + 8, info_y + 8, info_width - 16, 35)
        self.draw_3d_panel(screen, inner_rect, (35, 35, 50), (70, 70, 90))
        
        name_text = self.font.render(f"{name} (预览)", True, WHITE)
        screen.blit(name_text, (info_x + 15, info_y + 15))
        
        stats_rect = pygame.Rect(info_x + 8, info_y + 48, info_width - 16, 85)
        self.draw_3d_panel(screen, stats_rect, (40, 40, 55), (70, 70, 85))
        
        damage_text = self.small_font.render(f"伤害: {damage}", True, WHITE)
        screen.blit(damage_text, (info_x + 15, info_y + 55))
        
        range_text = self.small_font.render(f"范围: {tower_range}", True, WHITE)
        screen.blit(range_text, (info_x + 15, info_y + 80))
        
        fire_rate_text = self.small_font.render(f"攻速: {fire_rate}ms", True, WHITE)
        screen.blit(fire_rate_text, (info_x + 15, info_y + 105))
        
        current_y = 138
        
        if element:
            element_rect = pygame.Rect(info_x + 8, info_y + current_y, info_width - 16, 35)
            self.draw_3d_panel(screen, element_rect, (40, 35, 55), (70, 60, 85))
            
            element_name = {
                "fire": "火元素(克制土元素)",
                "water": "水元素(克制火元素)",
                "earth": "土元素(克制风元素)",
                "air": "风元素(克制水元素)"
            }.get(element, element)
            
            element_text = self.small_font.render(f"元素: {element_name}", True, ELEMENT_COLORS[element])
            screen.blit(element_text, (info_x + 15, info_y + current_y + 7))
            current_y += 40
        
        if special_features:
            special_rect = pygame.Rect(info_x + 8, info_y + current_y, info_width - 16, 30 + len(special_features) * 22)
            self.draw_3d_panel(screen, special_rect, (50, 40, 60), (90, 70, 100))
            
            special_title = self.small_font.render("特殊能力:", True, YELLOW)
            screen.blit(special_title, (info_x + 15, info_y + current_y + 7))
            
            for i, feature in enumerate(special_features):
                feature_text = self.tiny_font.render(feature, True, (200, 200, 220))
                screen.blit(feature_text, (info_x + 25, info_y + current_y + 32 + i * 22))
            current_y += 35 + len(special_features) * 22
        
        cost_rect = pygame.Rect(info_x + 8, info_y + info_height - 45, info_width - 16, 35)
        self.draw_3d_panel(screen, cost_rect, (45, 45, 55), (70, 70, 85))
        
        cost_text = self.small_font.render(f"购买价格: {cost}金", True, YELLOW)
        screen.blit(cost_text, (info_x + 20, info_y + info_height - 37))
    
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
                if self.game.skill_manager.use_skill(btn["type"], current_time, self.game.gold, self.game):
                    self.game.total_skills_used += 1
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
