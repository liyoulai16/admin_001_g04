import pygame
import sys
import random
from config import *
from map import GameMap
from enemy import Enemy, EnemySpawner
from tower import Tower, TowerManager
from ui import UI, get_chinese_font
from skill import SkillManager
from trap import TrapManager


class TowerDefenseGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = get_chinese_font(36)
        self.small_font = get_chinese_font(24)
        
        # 游戏状态
        self.game_state = MENU
        self.gold = STARTING_GOLD
        self.lives = STARTING_LIVES
        self.wave = STARTING_WAVE
        self.score = 0
        
        # 关卡系统
        self.current_level = 1
        self.level_completed = False
        
        # 游戏速度
        self.game_speed = DEFAULT_SPEED
        
        # 游戏对象
        self.game_map = GameMap()
        self.enemy_spawner = EnemySpawner(self.game_map)
        self.tower_manager = TowerManager(self.game_map)
        self.skill_manager = SkillManager()
        self.trap_manager = TrapManager(self.game_map)
        self.ui = UI(self)
        
        # 游戏变量
        self.selected_tower_type = None
        self.selected_tower = None
        self.selected_trap_type = None
        self.wave_in_progress = False
        self.wave_start_time = 0
        self.last_enemy_spawn = 0
        self.enemies_to_spawn = []
        self.paused = False
        
        # 地图选择
        self.current_map_index = 0
        self.available_maps = ["经典路径", "S型路径", "Z型路径"]
    
    def reset_game(self):
        self.gold = STARTING_GOLD
        self.lives = STARTING_LIVES
        self.wave = STARTING_WAVE
        self.score = 0
        self.current_level = 1
        self.level_completed = False
        self.game_speed = DEFAULT_SPEED
        self.game_map.load_map(self.current_map_index)
        self.enemy_spawner = EnemySpawner(self.game_map)
        self.tower_manager = TowerManager(self.game_map)
        self.skill_manager = SkillManager()
        self.trap_manager = TrapManager(self.game_map)
        self.selected_tower_type = None
        self.selected_tower = None
        self.selected_trap_type = None
        self.wave_in_progress = False
        self.enemies_to_spawn = []
        self.paused = False
    
    def get_max_waves_for_level(self):
        return LEVELS[self.current_level]["waves"]
    
    def start_next_level(self):
        self.current_level += 1
        if self.current_level > MAX_LEVELS:
            return False
        
        self.wave = STARTING_WAVE
        self.level_completed = False
        self.gold += LEVELS[self.current_level - 1]["gold_bonus"]
        self.enemy_spawner = EnemySpawner(self.game_map)
        self.wave_in_progress = False
        self.enemies_to_spawn = []
        return True
    
    def toggle_game_speed(self):
        if self.game_speed == GAME_SPEEDS["normal"]:
            self.game_speed = GAME_SPEEDS["double"]
        else:
            self.game_speed = GAME_SPEEDS["normal"]
    
    def return_to_menu(self):
        self.game_state = MENU
        self.reset_game()
    
    def start_wave(self):
        if self.wave_in_progress:
            return
        
        self.wave_in_progress = True
        self.wave_start_time = pygame.time.get_ticks()
        self.enemies_to_spawn = self.get_wave_enemies(self.wave)
        self.last_enemy_spawn = 0
    
    def get_wave_enemies(self, wave_num):
        enemies = []
        
        if wave_num in WAVE_TEMPLATES:
            template = WAVE_TEMPLATES[wave_num]
            for enemy_type, count in template:
                for _ in range(count):
                    enemies.append(enemy_type)
        else:
            basic_count = 10 + wave_num * 2
            fast_count = 5 + wave_num
            tank_count = 2 + wave_num // 2
            
            for _ in range(basic_count):
                enemies.append("basic")
            for _ in range(fast_count):
                enemies.append("fast")
            for _ in range(tank_count):
                enemies.append("tank")
            
            if wave_num > 10:
                elements = ["fire", "water", "earth", "air"]
                for _ in range(wave_num - 10):
                    enemies.append(random.choice(elements))
        
        random.shuffle(enemies)
        return enemies
    
    def spawn_enemy(self):
        if self.enemies_to_spawn:
            current_time = pygame.time.get_ticks()
            adjusted_interval = ENEMY_SPAWN_INTERVAL / self.game_speed
            if current_time - self.last_enemy_spawn >= adjusted_interval:
                enemy_type = self.enemies_to_spawn.pop(0)
                self.enemy_spawner.spawn_enemy(enemy_type)
                self.last_enemy_spawn = current_time
    
    def update(self):
        if self.paused:
            return
        
        current_time = pygame.time.get_ticks()
        
        # 生成敌人
        if self.wave_in_progress:
            self.spawn_enemy()
            
            # 检查波次是否结束
            if not self.enemies_to_spawn and len(self.enemy_spawner.enemies) == 0:
                self.wave_in_progress = False
                self.wave += 1
                
                # 检查是否完成当前关卡
                max_waves = self.get_max_waves_for_level()
                if self.wave > max_waves:
                    # 尝试进入下一关
                    if self.start_next_level():
                        self.level_completed = True
                    else:
                        # 所有关卡完成，游戏胜利
                        self.game_state = VICTORY
        
        # 更新敌人（应用游戏速度）
        for enemy in self.enemy_spawner.enemies[:]:
            # 多次更新以模拟加速效果
            update_count = int(self.game_speed)
            for _ in range(update_count):
                enemy.update()
            
            if enemy.reached_end:
                self.lives -= 1
                self.enemy_spawner.enemies.remove(enemy)
                if self.lives <= 0:
                    self.game_state = GAME_OVER
            elif enemy.health <= 0:
                self.gold += enemy.gold
                self.score += enemy.gold
                self.enemy_spawner.enemies.remove(enemy)
        
        # 更新塔（应用游戏速度）
        for _ in range(int(self.game_speed)):
            self.tower_manager.update(self.enemy_spawner.enemies, current_time)
        
        # 更新技能
        self.skill_manager.update(current_time, self.enemy_spawner.enemies)
        
        # 更新陷阱
        self.trap_manager.update(current_time, self.enemy_spawner.enemies)
    
    def draw(self):
        # 绘制背景
        self.screen.fill(WHITE)
        
        # 绘制地图
        self.game_map.draw(self.screen)
        
        # 绘制陷阱
        self.trap_manager.draw(self.screen)
        
        # 绘制敌人
        self.enemy_spawner.draw(self.screen)
        
        # 绘制塔
        self.tower_manager.draw(self.screen)
        
        # 绘制UI
        self.ui.draw(self.screen)
        
        # 绘制选中状态
        if self.selected_tower_type:
            mouse_pos = pygame.mouse.get_pos()
            grid_x = mouse_pos[0] // GRID_SIZE
            grid_y = mouse_pos[1] // GRID_SIZE
            if grid_y < GRID_ROWS:
                rect = pygame.Rect(grid_x * GRID_SIZE, grid_y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                if self.game_map.can_place_tower(grid_x, grid_y):
                    pygame.draw.rect(self.screen, GREEN, rect, 2)
                else:
                    pygame.draw.rect(self.screen, RED, rect, 2)
        
        if self.selected_trap_type:
            mouse_pos = pygame.mouse.get_pos()
            grid_x = mouse_pos[0] // GRID_SIZE
            grid_y = mouse_pos[1] // GRID_SIZE
            if grid_y < GRID_ROWS:
                rect = pygame.Rect(grid_x * GRID_SIZE, grid_y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                if self.game_map.is_path(grid_x, grid_y):
                    pygame.draw.rect(self.screen, PURPLE, rect, 2)
                else:
                    pygame.draw.rect(self.screen, RED, rect, 2)
        
        # 绘制关卡完成提示
        if self.level_completed:
            self.draw_level_complete()
        
        pygame.display.flip()
    
    def draw_level_complete(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        title_text = self.font.render(f"第 {self.current_level - 1} 关完成！", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title_text, title_rect)
        
        bonus_text = self.small_font.render(f"获得奖励金币: +{LEVELS[self.current_level - 1]['gold_bonus']}", True, YELLOW)
        bonus_rect = bonus_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(bonus_text, bonus_rect)
        
        next_text = self.small_font.render(f"准备进入第 {self.current_level} 关", True, WHITE)
        next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(next_text, next_rect)
        
        continue_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 80, 200, 60)
        pygame.draw.rect(self.screen, GREEN, continue_rect)
        pygame.draw.rect(self.screen, WHITE, continue_rect, 2)
        continue_text = self.font.render("继续", True, WHITE)
        continue_text_rect = continue_text.get_rect(center=continue_rect.center)
        self.screen.blit(continue_text, continue_text_rect)
        
        self.continue_button = continue_rect
    
    def draw_menu(self):
        self.screen.fill(LIGHT_GRAY)
        
        # 标题
        title_text = self.font.render(TITLE, True, BLACK)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # 地图选择
        map_text = self.font.render("选择地图:", True, BLACK)
        map_rect = map_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(map_text, map_rect)
        
        for i, map_name in enumerate(self.available_maps):
            color = GREEN if i == self.current_map_index else GRAY
            btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, 250 + i * 60, 200, 50)
            pygame.draw.rect(self.screen, color, btn_rect)
            btn_text = self.font.render(map_name, True, WHITE)
            btn_text_rect = btn_text.get_rect(center=btn_rect.center)
            self.screen.blit(btn_text, btn_text_rect)
        
        # 开始按钮
        start_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 150, 200, 60)
        pygame.draw.rect(self.screen, BLUE, start_rect)
        start_text = self.font.render("开始游戏", True, WHITE)
        start_text_rect = start_text.get_rect(center=start_rect.center)
        self.screen.blit(start_text, start_text_rect)
        
        pygame.display.flip()
    
    def draw_game_over(self):
        self.screen.fill(LIGHT_GRAY)
        
        title_text = self.font.render("游戏结束", True, RED)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        score_text = self.font.render(f"最终得分: {self.score}", True, BLACK)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 250))
        self.screen.blit(score_text, score_rect)
        
        wave_text = self.font.render(f"到达波次: {self.wave}", True, BLACK)
        wave_rect = wave_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(wave_text, wave_rect)
        
        restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 200, 200, 60)
        pygame.draw.rect(self.screen, BLUE, restart_rect)
        restart_text = self.font.render("重新开始", True, WHITE)
        restart_text_rect = restart_text.get_rect(center=restart_rect.center)
        self.screen.blit(restart_text, restart_text_rect)
        
        menu_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 120, 200, 60)
        pygame.draw.rect(self.screen, GRAY, menu_rect)
        menu_text = self.font.render("返回菜单", True, WHITE)
        menu_text_rect = menu_text.get_rect(center=menu_rect.center)
        self.screen.blit(menu_text, menu_text_rect)
        
        pygame.display.flip()
    
    def draw_victory(self):
        self.screen.fill(LIGHT_GRAY)
        
        title_text = self.font.render("胜利！", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        score_text = self.font.render(f"最终得分: {self.score}", True, BLACK)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 250))
        self.screen.blit(score_text, score_rect)
        
        lives_text = self.font.render(f"剩余生命: {self.lives}", True, BLACK)
        lives_rect = lives_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(lives_text, lives_rect)
        
        restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 200, 200, 60)
        pygame.draw.rect(self.screen, BLUE, restart_rect)
        restart_text = self.font.render("再玩一次", True, WHITE)
        restart_text_rect = restart_text.get_rect(center=restart_rect.center)
        self.screen.blit(restart_text, restart_text_rect)
        
        menu_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 120, 200, 60)
        pygame.draw.rect(self.screen, GRAY, menu_rect)
        menu_text = self.font.render("返回菜单", True, WHITE)
        menu_text_rect = menu_text.get_rect(center=menu_rect.center)
        self.screen.blit(menu_text, menu_text_rect)
        
        pygame.display.flip()
    
    def handle_menu_click(self, pos):
        # 检查地图选择
        for i in range(len(self.available_maps)):
            btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, 250 + i * 60, 200, 50)
            if btn_rect.collidepoint(pos):
                self.current_map_index = i
                return
        
        # 检查开始按钮
        start_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 150, 200, 60)
        if start_rect.collidepoint(pos):
            self.reset_game()
            self.game_state = PLAYING
    
    def handle_game_over_click(self, pos):
        restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 200, 200, 60)
        if restart_rect.collidepoint(pos):
            self.reset_game()
            self.game_state = PLAYING
        
        menu_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 120, 200, 60)
        if menu_rect.collidepoint(pos):
            self.game_state = MENU
    
    def handle_playing_click(self, pos):
        # 检查关卡完成界面的继续按钮
        if self.level_completed:
            if hasattr(self, 'continue_button') and self.continue_button.collidepoint(pos):
                self.level_completed = False
            return
        
        if pos[1] >= SCREEN_HEIGHT - UI_HEIGHT:
            self.ui.handle_click(pos)
            return
        
        # 检查已有塔的点击
        grid_x = pos[0] // GRID_SIZE
        grid_y = pos[1] // GRID_SIZE
        
        clicked_tower = self.tower_manager.get_tower_at(grid_x, grid_y)
        if clicked_tower:
            self.selected_tower = clicked_tower
            self.selected_tower_type = None
            self.selected_trap_type = None
            return
        
        # 放置塔
        if self.selected_tower_type:
            if self.tower_manager.place_tower(grid_x, grid_y, self.selected_tower_type, self.gold):
                tower_config = TOWER_TYPES[self.selected_tower_type]
                self.gold -= tower_config["cost"]
                self.selected_tower_type = None
            return
        
        # 放置陷阱
        if self.selected_trap_type:
            if self.trap_manager.place_trap(grid_x, grid_y, self.selected_trap_type, self.gold):
                trap_config = TRAP_TYPES[self.selected_trap_type]
                self.gold -= trap_config["cost"]
                self.selected_trap_type = None
            return
        
        # 清除选中
        self.selected_tower = None
        self.selected_tower_type = None
        self.selected_trap_type = None
    
    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.game_state == MENU:
                        self.handle_menu_click(event.pos)
                    elif self.game_state == PLAYING:
                        self.handle_playing_click(event.pos)
                    elif self.game_state in [GAME_OVER, VICTORY]:
                        self.handle_game_over_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if self.game_state == PLAYING:
                        if event.key == pygame.K_SPACE:
                            self.paused = not self.paused
                        elif event.key == pygame.K_ESCAPE:
                            self.selected_tower_type = None
                            self.selected_tower = None
                            self.selected_trap_type = None
                        elif event.key == pygame.K_f:
                            self.toggle_game_speed()
                        elif event.key == pygame.K_m:
                            self.return_to_menu()
            
            if self.game_state == MENU:
                self.draw_menu()
            elif self.game_state == PLAYING:
                self.update()
                self.draw()
            elif self.game_state == GAME_OVER:
                self.draw_game_over()
            elif self.game_state == VICTORY:
                self.draw_victory()
            
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = TowerDefenseGame()
    game.run()
