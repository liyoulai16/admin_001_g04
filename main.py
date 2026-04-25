import pygame
import sys
import random
import json
import os
import math
from config import *
from map import GameMap
from enemy import Enemy, EnemySpawner
from tower import Tower, TowerManager
from ui import UI, get_chinese_font
from skill import SkillManager
from trap import TrapManager

SAVE_FILE = "tower_defense_save.json"


class FallingGold:
    def __init__(self, x, target_y, amount, start_time):
        self.x = x
        self.y = -GOLD_DROP_SIZE
        self.target_y = target_y
        self.amount = amount
        self.start_time = start_time
        self.size = GOLD_DROP_SIZE
        self.active = True
        self.collected = False
        self.fall_speed = 3.0
        
        self.rotation = 0
        self.pulse_phase = random.random() * math.pi * 2
        self.collect_animation = 0
        self.collecting = False
    
    def update(self, current_time, game_speed=1.0):
        if not self.active:
            return
        
        if self.collecting:
            self.collect_animation += 1
            if self.collect_animation > 15:
                self.active = False
            return
        
        adjusted_speed = self.fall_speed * game_speed
        if self.y < self.target_y:
            self.y += adjusted_speed
            if self.y > self.target_y:
                self.y = self.target_y
        
        self.rotation += 0.05 * game_speed
    
    def is_clicked(self, pos):
        if not self.active or self.collecting:
            return False
        
        dx = pos[0] - self.x
        dy = pos[1] - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= self.size + 5
    
    def collect(self):
        if self.collecting:
            return 0
        self.collecting = True
        return self.amount
    
    def draw(self, screen):
        if not self.active:
            return
        
        current_time = pygame.time.get_ticks()
        
        if self.collecting:
            scale = 1.0 + self.collect_animation * 0.1
            alpha = 255 - self.collect_animation * 17
            size = int(self.size * scale)
            
            collect_surf = pygame.Surface((size * 2 + 20, size * 2 + 20), pygame.SRCALPHA)
            center_x = size + 10
            center_y = size + 10
            
            for layer in range(3, 0, -1):
                layer_size = size + layer * 3
                layer_alpha = int(alpha * (layer / 5))
                pygame.draw.circle(collect_surf, YELLOW + (layer_alpha,),
                                 (center_x, center_y), layer_size)
            
            pygame.draw.circle(collect_surf, GOLD + (alpha,),
                             (center_x, center_y), size)
            pygame.draw.circle(collect_surf, (255, 240, 100) + (alpha,),
                             (center_x - size // 3, center_y - size // 3), size // 3)
            
            screen.blit(collect_surf, (self.x - size - 10, self.y - size - 10))
            
            font = get_chinese_font(20)
            plus_text = font.render(f"+{self.amount}", True, YELLOW)
            plus_alpha = max(0, alpha)
            plus_surf = pygame.Surface((plus_text.get_width() + 10, plus_text.get_height() + 10), pygame.SRCALPHA)
            plus_surf.blit(plus_text, (5, 5))
            plus_surf.set_alpha(plus_alpha)
            screen.blit(plus_surf, (self.x - plus_text.get_width() // 2, 
                                   self.y - size - 30 - self.collect_animation * 3))
            return
        
        pulse = (math.sin(current_time / 200 + self.pulse_phase) + 1) / 2
        glow_size = self.size + 8 + int(pulse * 4)
        
        glow_surf = pygame.Surface((glow_size * 2 + 10, glow_size * 2 + 10), pygame.SRCALPHA)
        glow_center = glow_size + 5
        
        for layer in range(3, 0, -1):
            layer_size = glow_size - layer * 3
            layer_alpha = 20 + layer * 15
            pygame.draw.circle(glow_surf, GOLD + (layer_alpha,),
                             (glow_center, glow_center), layer_size)
        
        screen.blit(glow_surf, (self.x - glow_size - 5, self.y - glow_size - 5))
        
        gold_surf = pygame.Surface((self.size * 2 + 10, self.size * 2 + 10), pygame.SRCALPHA)
        gold_center = self.size + 5
        
        pygame.draw.circle(gold_surf, DARK_GOLD,
                         (gold_center, gold_center), self.size)
        pygame.draw.circle(gold_surf, GOLD,
                         (gold_center, gold_center), self.size - 3)
        pygame.draw.circle(gold_surf, (255, 240, 150),
                         (gold_center, gold_center), self.size - 6)
        
        pygame.draw.circle(gold_surf, (255, 255, 200),
                         (gold_center - self.size // 3, gold_center - self.size // 3), 
                         self.size // 3)
        
        font = get_chinese_font(16)
        text = font.render("$", True, (150, 100, 0))
        text_rect = text.get_rect(center=(gold_center, gold_center))
        gold_surf.blit(text, text_rect)
        
        rotated_surf = pygame.transform.rotate(gold_surf, math.degrees(self.rotation) % 360)
        rotated_rect = rotated_surf.get_rect(center=(self.x, self.y))
        screen.blit(rotated_surf, rotated_rect)


class TowerDefenseGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = get_chinese_font(36)
        self.small_font = get_chinese_font(24)
        self.tiny_font = get_chinese_font(18)
        
        # 游戏状态
        self.game_state = MENU
        self.gold = STARTING_GOLD
        self.lives = STARTING_LIVES
        self.wave = STARTING_WAVE
        self.score = 0
        
        # 弹窗状态
        self.show_instructions = False
        self.instructions_page = 1
        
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
        
        # 地图选择 - 仅保留经典模式
        self.current_map_index = 0
        self.available_maps = ["经典模式"]
        
        # 关卡进度
        self.highest_unlocked_level = 1
        self.selected_level = 1
        self.level_stars = {}  # 存储每关的星级评价: {level: stars}
        self.level_page = 1
        self.LEVELS_PER_PAGE = 10
        
        # 目标装饰物（用于让防御塔攻击资源）
        self.target_decoration = None
        
        # 玩家指定的攻击目标敌人
        self.targeted_enemy = None
        
        # 查看属性的敌人（右键点击）
        self.inspected_enemy = None
        
        # 查看属性的防御塔（右键点击）
        self.inspected_tower = None
        self.inspected_tower_type = None
        
        # 成就系统
        self.unlocked_achievements = []
        self.total_gold_earned = 0
        self.total_enemies_killed = 0
        self.total_skills_used = 0
        self.total_towers_built = 0
        self.used_max_speed = False
        
        # 成就界面状态
        self.show_achievements = False
        
        # 掉落金币系统
        self.falling_golds = []
        self.last_gold_drop_time = 0
        
        # 加载保存的进度
        self.load_progress()
    
    def save_progress(self):
        save_data = {
            "highest_unlocked_level": self.highest_unlocked_level,
            "current_map_index": self.current_map_index,
            "level_stars": self.level_stars,
            "unlocked_achievements": self.unlocked_achievements
        }
        try:
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存进度失败: {e}")
            return False
    
    def load_progress(self):
        if not os.path.exists(SAVE_FILE):
            return False
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
                self.highest_unlocked_level = save_data.get("highest_unlocked_level", 1)
                self.current_map_index = save_data.get("current_map_index", 0)
                self.level_stars = save_data.get("level_stars", {})
                self.unlocked_achievements = save_data.get("unlocked_achievements", [])
            return True
        except Exception as e:
            print(f"加载进度失败: {e}")
            return False
    
    def get_level_stars(self, level):
        return self.level_stars.get(str(level), 0) if isinstance(level, int) else self.level_stars.get(level, 0)
    
    def set_level_stars(self, level, stars):
        current_stars = self.get_level_stars(level)
        if stars > current_stars:
            self.level_stars[str(level)] = stars
            self.save_progress()
    
    def save_game_state(self):
        towers_data = []
        for tower in self.tower_manager.towers:
            towers_data.append({
                "grid_x": tower.grid_x,
                "grid_y": tower.grid_y,
                "tower_type": tower.tower_type,
                "level": tower.level,
                "damage": tower.damage,
                "range": tower.range,
                "upgrade_cost": tower.upgrade_cost
            })
        
        traps_data = []
        for trap in self.trap_manager.traps:
            traps_data.append({
                "grid_x": trap.grid_x,
                "grid_y": trap.grid_y,
                "trap_type": trap.trap_type,
                "activated": trap.activated,
                "end_time": trap.end_time
            })
        
        save_data = {
            "game_state": "playing",
            "gold": self.gold,
            "lives": self.lives,
            "wave": self.wave,
            "score": self.score,
            "current_level": self.current_level,
            "current_map_index": self.current_map_index,
            "game_speed": self.game_speed,
            "highest_unlocked_level": self.highest_unlocked_level,
            "towers": towers_data,
            "traps": traps_data,
            "skill_cooldowns": self.skill_manager.cooldowns
        }
        
        try:
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存游戏状态失败: {e}")
            return False
    
    def load_game_state(self):
        if not os.path.exists(SAVE_FILE):
            return False
        
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
                
                if save_data.get("game_state") != "playing":
                    return False
                
                self.gold = save_data.get("gold", STARTING_GOLD)
                self.lives = save_data.get("lives", STARTING_LIVES)
                self.wave = save_data.get("wave", STARTING_WAVE)
                self.score = save_data.get("score", 0)
                self.current_level = save_data.get("current_level", 1)
                self.current_map_index = save_data.get("current_map_index", 0)
                self.game_speed = save_data.get("game_speed", DEFAULT_SPEED)
                self.highest_unlocked_level = save_data.get("highest_unlocked_level", 1)
                
                self.game_map.load_map(self.current_map_index)
                self.enemy_spawner = EnemySpawner(self.game_map)
                self.tower_manager = TowerManager(self.game_map)
                self.skill_manager = SkillManager()
                self.trap_manager = TrapManager(self.game_map)
                
                towers_data = save_data.get("towers", [])
                for tower_data in towers_data:
                    tower_type = tower_data.get("tower_type")
                    grid_x = tower_data.get("grid_x")
                    grid_y = tower_data.get("grid_y")
                    
                    if self.tower_manager.place_tower(grid_x, grid_y, tower_type, float('inf')):
                        tower = self.tower_manager.get_tower_at(grid_x, grid_y)
                        if tower:
                            tower.level = tower_data.get("level", 1)
                            tower.damage = tower_data.get("damage", tower.damage)
                            tower.range = tower_data.get("range", tower.range)
                            tower.upgrade_cost = tower_data.get("upgrade_cost", tower.upgrade_cost)
                
                traps_data = save_data.get("traps", [])
                for trap_data in traps_data:
                    trap_type = trap_data.get("trap_type")
                    grid_x = trap_data.get("grid_x")
                    grid_y = trap_data.get("grid_y")
                    
                    if self.trap_manager.place_trap(grid_x, grid_y, trap_type, float('inf')):
                        trap = self.trap_manager.trap_grid.get((grid_x, grid_y))
                        if trap:
                            trap.activated = trap_data.get("activated", False)
                            trap.end_time = trap_data.get("end_time", 0)
                
                skill_cooldowns = save_data.get("skill_cooldowns", {})
                for skill_type, cooldown_end in skill_cooldowns.items():
                    self.skill_manager.cooldowns[skill_type] = cooldown_end
                
                self.selected_tower_type = None
                self.selected_tower = None
                self.selected_trap_type = None
                self.wave_in_progress = False
                self.enemies_to_spawn = []
                self.paused = False
                
                return True
        except Exception as e:
            print(f"加载游戏状态失败: {e}")
            return False
    
    def has_saved_game(self):
        if not os.path.exists(SAVE_FILE):
            return False
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
                return save_data.get("game_state") == "playing"
        except:
            return False
    
    def reset_game(self):
        self.gold = STARTING_GOLD
        self.lives = STARTING_LIVES
        self.wave = STARTING_WAVE
        self.score = 0
        self.current_level = 1
        self.level_completed = False
        self.game_speed = DEFAULT_SPEED
        self.game_map.load_map(self.current_level)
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
        self.completed_level = 0
        self.completed_stars = 0
        self.completed_gold_bonus = 0
        self.target_decoration = None
        self.targeted_enemy = None
        
        self.total_gold_earned = 0
        self.total_enemies_killed = 0
        self.total_skills_used = 0
        self.total_towers_built = 0
        self.used_max_speed = False
        
        self.falling_golds = []
        self.last_gold_drop_time = 0
    
    def get_max_waves_for_level(self):
        return LEVELS[self.current_level]["waves"]
    
    def calculate_stars(self, remaining_lives, max_lives=STARTING_LIVES):
        life_ratio = remaining_lives / max_lives
        if life_ratio >= STAR_RATINGS[3]:
            return 3
        elif life_ratio >= STAR_RATINGS[2]:
            return 2
        elif life_ratio >= STAR_RATINGS[1]:
            return 1
        return 0
    
    def start_next_level(self):
        self.current_level += 1
        if self.current_level > MAX_LEVELS:
            return False
        
        self.wave = STARTING_WAVE
        self.level_completed = False
        self.game_map.load_map(self.current_level)
        self.enemy_spawner = EnemySpawner(self.game_map)
        self.tower_manager = TowerManager(self.game_map)
        self.trap_manager = TrapManager(self.game_map)
        self.wave_in_progress = False
        self.enemies_to_spawn = []
        return True
    
    def complete_level(self):
        self.completed_level = self.current_level
        self.completed_stars = self.calculate_stars(self.lives)
        self.completed_gold_bonus = LEVELS[self.current_level]["gold_bonus"]
        
        self.set_level_stars(self.current_level, self.completed_stars)
        
        if self.current_level < MAX_LEVELS:
            self.highest_unlocked_level = max(self.highest_unlocked_level, self.current_level + 1)
        
        self.check_achievements()
        self.save_progress()
        
        self.gold += self.completed_gold_bonus
        self.game_state = LEVEL_COMPLETE
    
    def toggle_game_speed(self):
        speed_order = [
            GAME_SPEEDS["normal"],
            GAME_SPEEDS["double"],
            GAME_SPEEDS["triple"],
            GAME_SPEEDS["quad"]
        ]
        current_index = speed_order.index(self.game_speed)
        next_index = (current_index + 1) % len(speed_order)
        self.game_speed = speed_order[next_index]
        
        if self.game_speed == GAME_SPEEDS["quad"]:
            self.used_max_speed = True
    
    def check_achievements(self):
        new_unlocks = []
        
        for achievement_id, achievement in ACHIEVEMENTS.items():
            if achievement_id not in self.unlocked_achievements:
                try:
                    if achievement["unlock_condition"](self):
                        self.unlocked_achievements.append(achievement_id)
                        new_unlocks.append(achievement)
                        print(f"成就解锁: {achievement['name']}")
                except Exception as e:
                    pass
        
        if new_unlocks:
            self.save_progress()
        
        return new_unlocks
    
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
        self.last_gold_drop_time = self.wave_start_time
        self.skill_manager.set_battle_wave(True, self.wave_start_time)
    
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
        current_time = pygame.time.get_ticks()
        
        if self.paused:
            if not self.skill_manager.is_paused:
                self.skill_manager.pause_cooldowns(current_time)
            return
        
        if self.skill_manager.is_paused:
            self.skill_manager.resume_cooldowns(current_time)
        
        # 生成敌人
        if self.wave_in_progress:
            self.spawn_enemy()
            
            # 生成掉落金币（根据游戏速度调整间隔）
            adjusted_interval = GOLD_DROP_INTERVAL / self.game_speed
            if current_time - self.last_gold_drop_time >= adjusted_interval:
                self.spawn_gold(current_time)
            
            # 检查波次是否结束
            if not self.enemies_to_spawn and len(self.enemy_spawner.enemies) == 0:
                self.wave_in_progress = False
                self.skill_manager.set_battle_wave(False, current_time)
                self.wave += 1
                
                # 清除未收集的金币
                self.falling_golds = []
                
                # 检查是否完成当前关卡
                max_waves = self.get_max_waves_for_level()
                if self.wave > max_waves:
                    self.complete_level()
        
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
                self.total_gold_earned += enemy.gold
                self.total_enemies_killed += 1
                self.enemy_spawner.enemies.remove(enemy)
        
        # 更新塔（应用游戏速度）
        for _ in range(int(self.game_speed)):
            gold_earned = self.tower_manager.update(
                self.enemy_spawner.enemies, 
                current_time, 
                self.target_decoration,
                self.game_map,
                self.targeted_enemy,
                self.game_speed
            )
            if gold_earned > 0:
                self.gold += gold_earned
                self.score += gold_earned
            if self.target_decoration and self.target_decoration.get("destroyed", False):
                self.target_decoration = None
            if self.targeted_enemy and self.targeted_enemy.health <= 0:
                self.targeted_enemy = None
        
        # 更新技能
        self.skill_manager.update(current_time, self.enemy_spawner.enemies, self.game_speed)
        
        # 更新陷阱
        self.trap_manager.update(current_time, self.enemy_spawner.enemies)
        
        # 更新掉落金币
        self.update_falling_golds(current_time)
    
    def spawn_gold(self, current_time):
        self.last_gold_drop_time = current_time
        
        margin = 50
        x = random.randint(margin, SCREEN_WIDTH - margin)
        target_y = random.randint(100, SCREEN_HEIGHT - UI_HEIGHT - 100)
        
        falling_gold = FallingGold(x, target_y, GOLD_DROP_AMOUNT, current_time)
        self.falling_golds.append(falling_gold)
    
    def update_falling_golds(self, current_time):
        for gold in self.falling_golds[:]:
            gold.update(current_time, self.game_speed)
            if not gold.active:
                self.falling_golds.remove(gold)
    
    def collect_gold(self, pos):
        for gold in self.falling_golds[:]:
            if gold.is_clicked(pos):
                amount = gold.collect()
                if amount > 0:
                    self.gold += amount
                    self.total_gold_earned += amount
                return True
        return False
    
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
        
        # 绘制流星效果
        self.skill_manager.draw_meteors(self.screen)
        
        # 绘制掉落金币
        for gold in self.falling_golds:
            gold.draw(self.screen)
        
        # 绘制选中敌人的视觉效果
        if self.targeted_enemy and self.targeted_enemy.health > 0:
            current_time = pygame.time.get_ticks()
            target_x = int(self.targeted_enemy.x)
            target_y = int(self.targeted_enemy.y)
            target_size = self.targeted_enemy.size
            
            pulse = int(math.sin(current_time / 200) * 5)
            target_radius = target_size + 15 + pulse
            
            pygame.draw.circle(self.screen, RED, (target_x, target_y), target_radius, 3)
            pygame.draw.circle(self.screen, (255, 100, 100), (target_x, target_y), target_radius - 5, 1)
            
            cross_size = 12
            pygame.draw.line(self.screen, RED, 
                           (target_x - cross_size, target_y - cross_size),
                           (target_x + cross_size, target_y + cross_size), 2)
            pygame.draw.line(self.screen, RED,
                           (target_x + cross_size, target_y - cross_size),
                           (target_x - cross_size, target_y + cross_size), 2)
            
            for tower in self.tower_manager.towers:
                tower_dist = math.sqrt((tower.x - target_x) ** 2 + (tower.y - target_y) ** 2)
                if tower_dist <= tower.range:
                    pygame.draw.circle(self.screen, (255, 50, 50), (tower.x, tower.y), tower.range, 2)
        
        # 绘制查看属性敌人的高亮效果
        if self.inspected_enemy and self.inspected_enemy.health > 0:
            current_time = pygame.time.get_ticks()
            inspect_x = int(self.inspected_enemy.x)
            inspect_y = int(self.inspected_enemy.y)
            inspect_size = self.inspected_enemy.size
            
            pulse = int(math.sin(current_time / 300) * 8)
            inspect_radius = inspect_size + 20 + pulse
            
            inspect_glow = pygame.Surface((inspect_radius * 2 + 20, inspect_radius * 2 + 20), pygame.SRCALPHA)
            pygame.draw.circle(inspect_glow, CYAN + (25,), 
                             (inspect_radius + 10, inspect_radius + 10), inspect_radius, 3)
            pygame.draw.circle(inspect_glow, (100, 255, 255) + (15,), 
                             (inspect_radius + 10, inspect_radius + 10), inspect_radius - 5)
            self.screen.blit(inspect_glow, (inspect_x - inspect_radius - 10, inspect_y - inspect_radius - 10))
        
        # 绘制UI
        self.ui.draw(self.screen)
        
        # 绘制敌人属性面板
        if self.inspected_enemy and self.inspected_enemy.health > 0:
            self.ui.draw_enemy_info(self.screen, self.inspected_enemy)
        
        # 绘制防御塔属性面板
        if self.inspected_tower:
            self.ui.draw_tower_inspect_info(self.screen, self.inspected_tower)
        elif self.inspected_tower_type:
            self.ui.draw_tower_type_inspect_info(self.screen, self.inspected_tower_type)
        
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
        
        pygame.display.flip()
    
    def draw_level_complete(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        title_text = self.font.render(f"第 {self.completed_level} 关完成！", True, GOLD)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        star_y = 250
        star_size = 60
        
        for i in range(3):
            star_x = SCREEN_WIDTH // 2 - 100 + i * 100
            
            if i < self.completed_stars:
                pygame.draw.polygon(self.screen, GOLD, [
                    (star_x, star_y - star_size // 2),
                    (star_x + star_size // 4, star_y),
                    (star_x, star_y + star_size // 2),
                    (star_x - star_size // 4, star_y)
                ])
                pygame.draw.polygon(self.screen, (200, 150, 0), [
                    (star_x, star_y - star_size // 2 + 5),
                    (star_x + star_size // 6, star_y),
                    (star_x, star_y + star_size // 2 - 5),
                    (star_x - star_size // 6, star_y)
                ])
            else:
                pygame.draw.polygon(self.screen, GRAY, [
                    (star_x, star_y - star_size // 2),
                    (star_x + star_size // 4, star_y),
                    (star_x, star_y + star_size // 2),
                    (star_x - star_size // 4, star_y)
                ], 3)
        
        stars_text = self.small_font.render(f"获得 {self.completed_stars} 星评价", True, WHITE)
        stars_rect = stars_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
        self.screen.blit(stars_text, stars_rect)
        
        bonus_text = self.small_font.render(f"获得奖励金币: +{self.completed_gold_bonus}", True, YELLOW)
        bonus_rect = bonus_text.get_rect(center=(SCREEN_WIDTH // 2, 400))
        self.screen.blit(bonus_text, bonus_rect)
        
        lives_text = self.small_font.render(f"剩余生命: {self.lives}/{STARTING_LIVES}", True, WHITE)
        lives_rect = lives_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.screen.blit(lives_text, lives_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        btn_width = 200
        btn_height = 60
        btn_y = SCREEN_HEIGHT - 150
        
        self.level_complete_confirm_button = None
        self.level_complete_next_button = None
        
        if self.completed_level < MAX_LEVELS:
            next_rect = pygame.Rect(SCREEN_WIDTH // 2 - btn_width - 20, btn_y, btn_width, btn_height)
            confirm_rect = pygame.Rect(SCREEN_WIDTH // 2 + 20, btn_y, btn_width, btn_height)
            
            next_hovered = next_rect.collidepoint(mouse_pos)
            confirm_hovered = confirm_rect.collidepoint(mouse_pos)
            
            if next_hovered:
                pygame.draw.rect(self.screen, (0, 200, 0), next_rect, border_radius=10)
                pygame.draw.rect(self.screen, GOLD, next_rect, 3, border_radius=10)
            else:
                pygame.draw.rect(self.screen, GREEN, next_rect, border_radius=10)
                pygame.draw.rect(self.screen, WHITE, next_rect, 2, border_radius=10)
            
            next_text = self.font.render("下一关", True, WHITE)
            next_text_rect = next_text.get_rect(center=next_rect.center)
            self.screen.blit(next_text, next_text_rect)
            self.level_complete_next_button = next_rect
            
            if confirm_hovered:
                pygame.draw.rect(self.screen, (50, 100, 255), confirm_rect, border_radius=10)
                pygame.draw.rect(self.screen, GOLD, confirm_rect, 3, border_radius=10)
            else:
                pygame.draw.rect(self.screen, BLUE, confirm_rect, border_radius=10)
                pygame.draw.rect(self.screen, WHITE, confirm_rect, 2, border_radius=10)
            
            confirm_text = self.font.render("确认", True, WHITE)
            confirm_text_rect = confirm_text.get_rect(center=confirm_rect.center)
            self.screen.blit(confirm_text, confirm_text_rect)
            self.level_complete_confirm_button = confirm_rect
        else:
            confirm_rect = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, btn_y, btn_width, btn_height)
            confirm_hovered = confirm_rect.collidepoint(mouse_pos)
            
            if confirm_hovered:
                pygame.draw.rect(self.screen, (50, 100, 255), confirm_rect, border_radius=10)
                pygame.draw.rect(self.screen, GOLD, confirm_rect, 3, border_radius=10)
            else:
                pygame.draw.rect(self.screen, BLUE, confirm_rect, border_radius=10)
                pygame.draw.rect(self.screen, WHITE, confirm_rect, 2, border_radius=10)
            
            confirm_text = self.font.render("确认", True, WHITE)
            confirm_text_rect = confirm_text.get_rect(center=confirm_rect.center)
            self.screen.blit(confirm_text, confirm_text_rect)
            self.level_complete_confirm_button = confirm_rect
            self.level_complete_next_button = None
        
        pygame.display.flip()
    
    def draw_decorative_background(self):
        for y in range(SCREEN_HEIGHT):
            t = y / SCREEN_HEIGHT
            r = int(100 + 80 * t)
            g = int(150 + 60 * t)
            b = int(180 + 40 * t)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        import random
        random.seed(42)
        
        for _ in range(15):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(30, 80)
            alpha = random.randint(20, 60)
            self.draw_tree_decoration(x, y, size, alpha)
        
        for _ in range(8):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            width = random.randint(40, 100)
            height = random.randint(20, 40)
            self.draw_cloud_decoration(x, y, width, height)
    
    def draw_tree_decoration(self, x, y, size, alpha):
        trunk_height = size // 3
        trunk_width = size // 6
        canopy_size = size
        
        trunk_rect = pygame.Rect(x - trunk_width // 2, y, trunk_width, trunk_height)
        pygame.draw.rect(self.screen, (101 + alpha // 2, 67 + alpha // 2, 33 + alpha // 2), trunk_rect)
        
        canopy_points = [
            (x, y - canopy_size),
            (x - canopy_size // 2, y),
            (x + canopy_size // 2, y)
        ]
        pygame.draw.polygon(self.screen, (34 + alpha, 139 + alpha // 2, 34 + alpha // 2), canopy_points)
    
    def draw_cloud_decoration(self, x, y, width, height):
        cloud_color = (255, 255, 255, 80)
        temp_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.ellipse(temp_surf, cloud_color, (0, 0, width, height))
        self.screen.blit(temp_surf, (x, y))
    
    def draw_menu_3d_button(self, rect, base_color, is_hovered, is_pressed=False):
        shadow_offset = 4
        highlight_color = tuple(min(c + 50, 255) for c in base_color)
        shadow_color = tuple(max(c - 40, 0) for c in base_color)
        
        button_shadow_surf = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
        pygame.draw.rect(button_shadow_surf, (0, 0, 0, 80), 
                        (4 + shadow_offset, 4 + shadow_offset, rect.width, rect.height), 
                        border_radius=15)
        self.screen.blit(button_shadow_surf, (rect.x - 4, rect.y - 4))
        
        if is_hovered:
            hover_color = tuple(min(c + 30, 255) for c in base_color)
            pygame.draw.rect(self.screen, hover_color, rect, border_radius=15)
            pygame.draw.rect(self.screen, GOLD, rect, 4, border_radius=15)
        else:
            pygame.draw.rect(self.screen, base_color, rect, border_radius=15)
            pygame.draw.rect(self.screen, WHITE, rect, 3, border_radius=15)
        
        inner_offset = 3
        inner_rect = pygame.Rect(rect.x + inner_offset, rect.y + inner_offset, 
                                 rect.width - inner_offset * 2, rect.height - inner_offset * 2)
        
        if is_pressed:
            inner_highlight = tuple(min(c + 15, 255) for c in base_color)
            pygame.draw.rect(self.screen, inner_highlight, inner_rect, border_radius=12)
        else:
            inner_highlight = tuple(min(c + 25, 255) for c in base_color)
            pygame.draw.rect(self.screen, inner_highlight, 
                           (inner_rect.x + 3, inner_rect.y + 3, inner_rect.width - 6, 5), border_radius=2)
            pygame.draw.rect(self.screen, inner_highlight, 
                           (inner_rect.x + 3, inner_rect.y + 3, 5, inner_rect.height - 6), border_radius=2)
        
        pygame.draw.rect(self.screen, highlight_color, 
                        (rect.x + 3, rect.y + 3, rect.width - 6, 5), border_radius=3)
        pygame.draw.rect(self.screen, highlight_color, 
                        (rect.x + 3, rect.y + 3, 5, rect.height - 6), border_radius=3)
        
        pygame.draw.rect(self.screen, shadow_color, 
                        (rect.x + 3, rect.y + rect.height - 8, rect.width - 6, 5), border_radius=3)
        pygame.draw.rect(self.screen, shadow_color, 
                        (rect.x + rect.width - 8, rect.y + 3, 5, rect.height - 6), border_radius=3)
    
    def draw_menu(self):
        self.draw_decorative_background()
        
        title_bg = pygame.Rect(SCREEN_WIDTH // 2 - 300, 40, 600, 120)
        pygame.draw.rect(self.screen, (30, 30, 50, 200), title_bg, border_radius=15)
        pygame.draw.rect(self.screen, GOLD, title_bg, 4, border_radius=15)
        
        title_text = self.font.render(TITLE, True, GOLD)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 85))
        self.screen.blit(title_text, title_rect)
        
        subtitle_text = self.small_font.render("策略塔防 · 元素克制 · 关卡挑战", True, (200, 220, 255))
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, 130))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        
        btn_width = 280
        btn_height = 80
        btn_spacing = 40
        total_height = btn_height * 3 + btn_spacing * 2
        start_y = SCREEN_HEIGHT // 2 - total_height // 2 + 50
        
        self.start_button = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, start_y, btn_width, btn_height)
        self.instructions_button = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, start_y + btn_height + btn_spacing, btn_width, btn_height)
        self.achievement_button = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, start_y + (btn_height + btn_spacing) * 2, btn_width, btn_height)
        
        start_hovered = self.start_button.collidepoint(mouse_pos)
        instructions_hovered = self.instructions_button.collidepoint(mouse_pos)
        achievement_hovered = self.achievement_button.collidepoint(mouse_pos)
        
        self.draw_menu_3d_button(self.start_button, GREEN, start_hovered)
        start_text = self.font.render("开始游戏", True, WHITE)
        start_text_rect = start_text.get_rect(center=self.start_button.center)
        self.screen.blit(start_text, start_text_rect)
        
        self.draw_menu_3d_button(self.instructions_button, BLUE, instructions_hovered)
        inst_btn_text = self.font.render("游戏说明", True, WHITE)
        inst_btn_rect = inst_btn_text.get_rect(center=self.instructions_button.center)
        self.screen.blit(inst_btn_text, inst_btn_rect)
        
        self.draw_menu_3d_button(self.achievement_button, (120, 100, 30), achievement_hovered)
        achievement_text = self.font.render("成就", True, WHITE)
        achievement_text_rect = achievement_text.get_rect(center=self.achievement_button.center)
        self.screen.blit(achievement_text, achievement_text_rect)
        
        if self.has_saved_game():
            tip_font = get_chinese_font(18)
            tip_text = tip_font.render("提示: 游戏中按S键保存进度", True, (200, 200, 220))
            self.screen.blit(tip_text, (20, SCREEN_HEIGHT - 30))
        
        if self.show_achievements:
            self.draw_achievements()
            return
        
        if self.show_instructions:
            self.draw_instructions_popup()
        
        pygame.display.flip()
    
    def draw_achievements(self):
        self.draw_decorative_background()
        
        mouse_pos = pygame.mouse.get_pos()
        current_time = pygame.time.get_ticks()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 80))
        self.screen.blit(overlay, (0, 0))
        
        panel_width = 900
        panel_height = 700
        panel_x = SCREEN_WIDTH // 2 - panel_width // 2
        panel_y = SCREEN_HEIGHT // 2 - panel_height // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        
        pygame.draw.rect(self.screen, (35, 35, 50), panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, (80, 80, 100), panel_rect, 3, border_radius=15)
        
        title_bg_rect = pygame.Rect(panel_x + 20, panel_y + 20, panel_width - 40, 60)
        pygame.draw.rect(self.screen, (45, 45, 65), title_bg_rect, border_radius=10)
        pygame.draw.rect(self.screen, (80, 80, 100), title_bg_rect, 2, border_radius=10)
        
        title_text = self.font.render("成就系统", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 50))
        
        title_shadow = self.font.render("成就系统", True, (50, 50, 60))
        self.screen.blit(title_shadow, (title_rect.x + 2, title_rect.y + 2))
        self.screen.blit(title_text, title_rect)
        
        unlocked_count = len(self.unlocked_achievements)
        total_count = len(ACHIEVEMENTS)
        progress_font = get_chinese_font(24)
        progress_text = progress_font.render(f"已解锁: {unlocked_count}/{total_count}", True, WHITE)
        progress_rect = progress_text.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 100))
        
        progress_bar_bg = pygame.Rect(panel_x + 150, panel_y + 115, panel_width - 300, 25)
        pygame.draw.rect(self.screen, (25, 25, 35), progress_bar_bg, border_radius=8)
        
        if total_count > 0:
            progress_ratio = unlocked_count / total_count
            progress_fill_width = int((panel_width - 300) * progress_ratio)
            if progress_fill_width > 0:
                progress_fill = pygame.Rect(panel_x + 150, panel_y + 115, progress_fill_width, 25)
                if progress_ratio >= 1.0:
                    fill_color = GOLD
                elif progress_ratio >= 0.5:
                    fill_color = (0, 200, 0)
                else:
                    fill_color = (0, 150, 200)
                pygame.draw.rect(self.screen, fill_color, progress_fill, border_radius=8)
        
        pygame.draw.rect(self.screen, (80, 80, 100), progress_bar_bg, 2, border_radius=8)
        self.screen.blit(progress_text, progress_rect)
        
        achievement_list_rect = pygame.Rect(panel_x + 30, panel_y + 160, panel_width - 60, panel_height - 250)
        pygame.draw.rect(self.screen, (25, 25, 35), achievement_list_rect, border_radius=10)
        pygame.draw.rect(self.screen, (60, 60, 80), achievement_list_rect, 1, border_radius=10)
        
        achievements = list(ACHIEVEMENTS.items())
        cols = 2
        rows = 5
        achievement_width = (panel_width - 100) // cols
        achievement_height = 85
        
        start_x = panel_x + 40
        start_y = panel_y + 165
        
        self.achievement_buttons = []
        
        for idx, (achievement_id, achievement) in enumerate(achievements):
            col = idx % cols
            row = idx // cols
            
            if row >= rows:
                break
            
            a_x = start_x + col * (achievement_width + 15)
            a_y = start_y + row * (achievement_height + 5)
            
            a_rect = pygame.Rect(a_x, a_y, achievement_width, achievement_height)
            is_unlocked = achievement_id in self.unlocked_achievements
            is_hovered = a_rect.collidepoint(mouse_pos)
            
            self.achievement_buttons.append({
                "rect": a_rect,
                "achievement_id": achievement_id,
                "achievement": achievement,
                "unlocked": is_unlocked
            })
            
            if is_unlocked:
                if is_hovered:
                    pulse = (math.sin(current_time / 300) + 1) / 2
                    pulse_alpha = int(20 * pulse)
                    hover_glow = pygame.Surface((achievement_width + 10, achievement_height + 10), pygame.SRCALPHA)
                    pygame.draw.rect(hover_glow, GOLD + (pulse_alpha + 30,),
                                   (5, 5, achievement_width, achievement_height), border_radius=10)
                    self.screen.blit(hover_glow, (a_x - 5, a_y - 5))
                
                pygame.draw.rect(self.screen, (50, 50, 70), a_rect, border_radius=10)
                pygame.draw.rect(self.screen, GOLD, a_rect, 2, border_radius=10)
                
                icon_font = get_chinese_font(36)
                icon_text = icon_font.render(ACHIEVEMENT_ICONS.get(achievement["icon"], "⭐"), True, GOLD)
                icon_rect = icon_text.get_rect(center=(a_x + 32, a_y + achievement_height // 2))
                self.screen.blit(icon_text, icon_rect)
                
                name_font = get_chinese_font(18)
                name_text = name_font.render(achievement["name"], True, WHITE)
                name_rect = name_text.get_rect(topleft=(a_x + 65, a_y + 15))
                self.screen.blit(name_text, name_rect)
                
                desc_font = get_chinese_font(14)
                desc_text = desc_font.render(achievement["description"], True, (180, 180, 200))
                desc_rect = desc_text.get_rect(topleft=(a_x + 65, a_y + 35))
                self.screen.blit(desc_text, desc_rect)
                
                status_font = get_chinese_font(12)
                status_text = status_font.render("✓ 已解锁", True, (0, 255, 100))
                status_rect = status_text.get_rect(topleft=(a_x + 65, a_y + 55))
                self.screen.blit(status_text, status_rect)
            else:
                pygame.draw.rect(self.screen, (35, 35, 45), a_rect, border_radius=10)
                pygame.draw.rect(self.screen, (60, 60, 70), a_rect, 2, border_radius=10)
                
                lock_icon_font = get_chinese_font(32)
                lock_icon_text = lock_icon_font.render(ACHIEVEMENT_ICONS.get(achievement["icon"], "⭐"), True, (60, 60, 80))
                lock_icon_rect = lock_icon_text.get_rect(center=(a_x + 32, a_y + achievement_height // 2))
                self.screen.blit(lock_icon_text, lock_icon_rect)
                
                name_font = get_chinese_font(18)
                name_text = name_font.render(achievement["name"], True, (150, 150, 170))
                name_rect = name_text.get_rect(topleft=(a_x + 65, a_y + 15))
                self.screen.blit(name_text, name_rect)
                
                desc_font = get_chinese_font(14)
                desc_text = desc_font.render(achievement["description"], True, (120, 120, 140))
                desc_rect = desc_text.get_rect(topleft=(a_x + 65, a_y + 35))
                self.screen.blit(desc_text, desc_rect)
                
                status_font = get_chinese_font(12)
                status_text = status_font.render("未解锁 🔒", True, (180, 100, 100))
                status_rect = status_text.get_rect(topleft=(a_x + 65, a_y + 55))
                self.screen.blit(status_text, status_rect)
        
        back_btn_width = 150
        back_btn_height = 50
        self.achievement_back_button = pygame.Rect(
            SCREEN_WIDTH // 2 - back_btn_width // 2,
            panel_y + panel_height - 70,
            back_btn_width,
            back_btn_height
        )
        back_hovered = self.achievement_back_button.collidepoint(mouse_pos)
        
        if back_hovered:
            pygame.draw.rect(self.screen, (50, 100, 255), self.achievement_back_button, border_radius=10)
            pygame.draw.rect(self.screen, GOLD, self.achievement_back_button, 3, border_radius=10)
        else:
            pygame.draw.rect(self.screen, BLUE, self.achievement_back_button, border_radius=10)
            pygame.draw.rect(self.screen, WHITE, self.achievement_back_button, 2, border_radius=10)
        
        back_font = get_chinese_font(24)
        back_text = back_font.render("返回", True, WHITE)
        back_text_rect = back_text.get_rect(center=self.achievement_back_button.center)
        self.screen.blit(back_text, back_text_rect)
        
        pygame.display.flip()
    
    def draw_instructions_popup(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        popup_width = 850
        popup_height = 700
        popup_x = SCREEN_WIDTH // 2 - popup_width // 2
        popup_y = SCREEN_HEIGHT // 2 - popup_height // 2
        
        popup_bg = pygame.Rect(popup_x, popup_y, popup_width, popup_height)
        pygame.draw.rect(self.screen, (35, 35, 50), popup_bg, border_radius=15)
        pygame.draw.rect(self.screen, GOLD, popup_bg, 3, border_radius=15)
        
        title_bg_rect = pygame.Rect(popup_x + 20, popup_y + 20, popup_width - 40, 60)
        pygame.draw.rect(self.screen, (45, 45, 65), title_bg_rect, border_radius=10)
        pygame.draw.rect(self.screen, (80, 80, 100), title_bg_rect, 2, border_radius=10)
        
        title_text = self.font.render("游戏说明", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, popup_y + 50))
        
        title_shadow = self.font.render("游戏说明", True, (50, 50, 60))
        self.screen.blit(title_shadow, (title_rect.x + 2, title_rect.y + 2))
        self.screen.blit(title_text, title_rect)
        
        content_rect = pygame.Rect(popup_x + 25, popup_y + 90, popup_width - 50, popup_height - 200)
        pygame.draw.rect(self.screen, (25, 25, 35), content_rect, border_radius=10)
        pygame.draw.rect(self.screen, (60, 60, 80), content_rect, 1, border_radius=10)
        
        section_font = get_chinese_font(20)
        text_font = get_chinese_font(16)
        
        pages = [
            [
                {
                    "title": "【基础操作】",
                    "items": [
                        "• 点击底部防御塔图标，然后点击地图空地放置防御塔",
                        "• 点击已有防御塔可进行升级（最高5级）或出售（获得50%金币）",
                        "• 点击\"开始波次\"按钮开始敌人进攻，击败所有敌人获得金币奖励",
                        "• 按空格键暂停/继续游戏，按F键切换游戏速度（1x/2x/3x/4x）"
                    ]
                },
                {
                    "title": "【元素克制】",
                    "items": [
                        "• 火克土：火焰塔对土元素敌人造成双倍伤害",
                        "• 水克火：寒冰塔对火元素敌人造成双倍伤害",
                        "• 土克风：岩石塔对风元素敌人造成双倍伤害",
                        "• 风克水：雷电塔对水元素敌人造成双倍伤害",
                        "• 克制时伤害x2，被克制时伤害减半"
                    ]
                }
            ],
            [
                {
                    "title": "【防御塔系统（一）】",
                    "items": [
                        "• 箭塔：基础防御塔，射速快，适合初期使用",
                        "• 火焰塔：火元素，高伤害，克制土元素敌人",
                        "• 寒冰塔：水元素，带减速效果，克制火元素敌人",
                        "• 岩石塔：土元素，高伤害，克制风元素敌人",
                        "• 雷电塔：风元素，连锁攻击，克制水元素敌人",
                        "• 冰冻塔：水元素，强力减速，持续4秒"
                    ]
                }
            ],
            [
                {
                    "title": "【防御塔系统（二）】",
                    "items": [
                        "• 毒塔：持续伤害，3秒内持续掉血",
                        "• 太阳塔：范围攻击，对周围所有敌人造成伤害",
                        "• 炮塔：溅射伤害，击中目标后伤害周围敌人",
                        "• 多重箭塔：同时攻击多个目标",
                        "• 水晶塔：高伤害单体攻击",
                        "• 激光塔：穿透伤害，对一条直线上的敌人造成伤害"
                    ]
                }
            ],
            [
                {
                    "title": "【技能系统】",
                    "items": [
                        "• 全场冰冻：消耗100金币，冰冻所有敌人3秒",
                        "• 流星雨：消耗150金币，召唤流星对所有敌人造成伤害",
                        "• 金币雨：消耗50金币，获得100金币奖励",
                        "• 技能仅在战斗波次中可用，有冷却时间"
                    ]
                },
                {
                    "title": "【陷阱系统】",
                    "items": [
                        "• 尖刺陷阱：放在路径上，敌人经过时受到一次性伤害",
                        "• 减速陷阱：放在路径上，持续10秒，敌人经过时减速",
                        "• 陷阱需要放置在敌人路径上，持续一段时间后消失"
                    ]
                },
                {
                    "title": "【关卡系统】",
                    "items": [
                        "• 游戏共30关，每关有固定波次",
                        "• 通关前一关解锁下一关，同时解锁更多防御塔类型",
                        "• 星级评价：剩余生命≥80%得3星，≥50%得2星，≥20%得1星",
                        "• 按S键保存当前游戏进度"
                    ]
                }
            ]
        ]
        
        total_pages = len(pages)
        if self.instructions_page < 1:
            self.instructions_page = 1
        if self.instructions_page > total_pages:
            self.instructions_page = total_pages
        
        current_page_data = pages[self.instructions_page - 1]
        
        y_offset = popup_y + 105
        
        for section in current_page_data:
            section_text = section_font.render(section["title"], True, GOLD)
            self.screen.blit(section_text, (popup_x + 40, y_offset))
            y_offset += 28
            
            for item in section["items"]:
                item_text = text_font.render(item, True, (200, 200, 220))
                self.screen.blit(item_text, (popup_x + 50, y_offset))
                y_offset += 24
            
            y_offset += 15
        
        mouse_pos = pygame.mouse.get_pos()
        
        self.prev_page_button = None
        self.next_page_button = None
        
        btn_width = 100
        btn_height = 40
        btn_y = popup_y + popup_height - 65
        
        if total_pages > 1:
            if self.instructions_page > 1:
                self.prev_page_button = pygame.Rect(popup_x + 25, btn_y, btn_width, btn_height)
                prev_hovered = self.prev_page_button.collidepoint(mouse_pos)
                
                if prev_hovered:
                    pygame.draw.rect(self.screen, (80, 80, 100), self.prev_page_button, border_radius=8)
                    pygame.draw.rect(self.screen, GOLD, self.prev_page_button, 3, border_radius=8)
                else:
                    pygame.draw.rect(self.screen, (60, 60, 80), self.prev_page_button, border_radius=8)
                    pygame.draw.rect(self.screen, WHITE, self.prev_page_button, 2, border_radius=8)
                
                prev_text = self.small_font.render("上一页", True, WHITE)
                prev_rect = prev_text.get_rect(center=self.prev_page_button.center)
                self.screen.blit(prev_text, prev_rect)
            
            if self.instructions_page < total_pages:
                self.next_page_button = pygame.Rect(popup_x + popup_width - 125, btn_y, btn_width, btn_height)
                next_hovered = self.next_page_button.collidepoint(mouse_pos)
                
                if next_hovered:
                    pygame.draw.rect(self.screen, (80, 80, 100), self.next_page_button, border_radius=8)
                    pygame.draw.rect(self.screen, GOLD, self.next_page_button, 3, border_radius=8)
                else:
                    pygame.draw.rect(self.screen, (60, 60, 80), self.next_page_button, border_radius=8)
                    pygame.draw.rect(self.screen, WHITE, self.next_page_button, 2, border_radius=8)
                
                next_text = self.small_font.render("下一页", True, WHITE)
                next_rect = next_text.get_rect(center=self.next_page_button.center)
                self.screen.blit(next_text, next_rect)
        
        page_font = get_chinese_font(18)
        page_text = page_font.render(f"第 {self.instructions_page} 页 / 共 {total_pages} 页", True, (200, 200, 220))
        page_text_rect = page_text.get_rect(center=(SCREEN_WIDTH // 2, btn_y + 20))
        self.screen.blit(page_text, page_text_rect)
        
        self.close_instructions_button = pygame.Rect(
            SCREEN_WIDTH // 2 - 80, 
            btn_y, 
            160, 45
        )
        
        close_hovered = self.close_instructions_button.collidepoint(mouse_pos)
        
        if close_hovered:
            pygame.draw.rect(self.screen, (200, 50, 50), self.close_instructions_button, border_radius=8)
            pygame.draw.rect(self.screen, GOLD, self.close_instructions_button, 3, border_radius=8)
        else:
            pygame.draw.rect(self.screen, RED, self.close_instructions_button, border_radius=8)
            pygame.draw.rect(self.screen, WHITE, self.close_instructions_button, 2, border_radius=8)
        
        close_text = self.small_font.render("关闭", True, WHITE)
        close_rect = close_text.get_rect(center=self.close_instructions_button.center)
        self.screen.blit(close_text, close_rect)
    
    def draw_game_over(self):
        for y in range(SCREEN_HEIGHT):
            color = (
                int(50 + 30 * (y / SCREEN_HEIGHT)),
                int(20 + 20 * (y / SCREEN_HEIGHT)),
                int(20 + 20 * (y / SCREEN_HEIGHT))
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        title_bg = pygame.Rect(SCREEN_WIDTH // 2 - 180, 100, 360, 80)
        pygame.draw.rect(self.screen, (80, 0, 0), title_bg, border_radius=15)
        pygame.draw.rect(self.screen, RED, title_bg, 4, border_radius=15)
        
        title_text = self.font.render("游戏结束", True, RED)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 140))
        self.screen.blit(title_text, title_rect)
        
        info_bg = pygame.Rect(SCREEN_WIDTH // 2 - 200, 220, 400, 120)
        pygame.draw.rect(self.screen, (60, 60, 80), info_bg, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, info_bg, 2, border_radius=10)
        
        score_font = get_chinese_font(28)
        score_text = score_font.render(f"最终得分: {self.score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 260))
        self.screen.blit(score_text, score_rect)
        
        wave_text = score_font.render(f"到达波次: {self.wave}", True, WHITE)
        wave_rect = wave_text.get_rect(center=(SCREEN_WIDTH // 2, 310))
        self.screen.blit(wave_text, wave_rect)
        
        restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT - 180, 200, 60)
        pygame.draw.rect(self.screen, BLUE, restart_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, restart_rect, 2, border_radius=10)
        restart_text = self.font.render("重新开始", True, WHITE)
        restart_text_rect = restart_text.get_rect(center=restart_rect.center)
        self.screen.blit(restart_text, restart_text_rect)
        self.restart_button = restart_rect
        
        menu_rect = pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT - 180, 200, 60)
        pygame.draw.rect(self.screen, GRAY, menu_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, menu_rect, 2, border_radius=10)
        menu_text = self.font.render("返回菜单", True, WHITE)
        menu_text_rect = menu_text.get_rect(center=menu_rect.center)
        self.screen.blit(menu_text, menu_text_rect)
        self.menu_button_game_over = menu_rect
        
        pygame.display.flip()
    
    def draw_victory(self):
        for y in range(SCREEN_HEIGHT):
            color = (
                int(20 + 30 * (y / SCREEN_HEIGHT)),
                int(60 + 40 * (y / SCREEN_HEIGHT)),
                int(20 + 30 * (y / SCREEN_HEIGHT))
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        title_bg = pygame.Rect(SCREEN_WIDTH // 2 - 150, 100, 300, 80)
        pygame.draw.rect(self.screen, (0, 80, 0), title_bg, border_radius=15)
        pygame.draw.rect(self.screen, GOLD, title_bg, 4, border_radius=15)
        
        title_text = self.font.render("胜 利 ！", True, GOLD)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 140))
        self.screen.blit(title_text, title_rect)
        
        info_bg = pygame.Rect(SCREEN_WIDTH // 2 - 200, 220, 400, 150)
        pygame.draw.rect(self.screen, (60, 80, 60), info_bg, border_radius=10)
        pygame.draw.rect(self.screen, GOLD, info_bg, 2, border_radius=10)
        
        score_font = get_chinese_font(28)
        score_text = score_font.render(f"最终得分: {self.score}", True, GOLD)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 260))
        self.screen.blit(score_text, score_rect)
        
        lives_text = score_font.render(f"剩余生命: {self.lives}", True, WHITE)
        lives_rect = lives_text.get_rect(center=(SCREEN_WIDTH // 2, 310))
        self.screen.blit(lives_text, lives_rect)
        
        level_text = score_font.render(f"通关关卡: {self.current_level}", True, CYAN)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, 360))
        self.screen.blit(level_text, level_rect)
        
        restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT - 180, 200, 60)
        pygame.draw.rect(self.screen, BLUE, restart_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, restart_rect, 2, border_radius=10)
        restart_text = self.font.render("再玩一次", True, WHITE)
        restart_text_rect = restart_text.get_rect(center=restart_rect.center)
        self.screen.blit(restart_text, restart_text_rect)
        self.restart_button_victory = restart_rect
        
        menu_rect = pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT - 180, 200, 60)
        pygame.draw.rect(self.screen, GRAY, menu_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, menu_rect, 2, border_radius=10)
        menu_text = self.font.render("返回菜单", True, WHITE)
        menu_text_rect = menu_text.get_rect(center=menu_rect.center)
        self.screen.blit(menu_text, menu_text_rect)
        self.menu_button_victory = menu_rect
        
        pygame.display.flip()
    
    def handle_menu_click(self, pos):
        if self.show_achievements:
            if hasattr(self, 'achievement_back_button') and self.achievement_back_button.collidepoint(pos):
                self.show_achievements = False
            return
        
        if self.show_instructions:
            if hasattr(self, 'prev_page_button') and self.prev_page_button and self.prev_page_button.collidepoint(pos):
                self.instructions_page -= 1
                return
            
            if hasattr(self, 'next_page_button') and self.next_page_button and self.next_page_button.collidepoint(pos):
                self.instructions_page += 1
                return
            
            if hasattr(self, 'close_instructions_button') and self.close_instructions_button.collidepoint(pos):
                self.show_instructions = False
                self.instructions_page = 1
            return
        
        if hasattr(self, 'achievement_button') and self.achievement_button.collidepoint(pos):
            self.show_achievements = True
            return
        
        if hasattr(self, 'instructions_button') and self.instructions_button.collidepoint(pos):
            self.show_instructions = True
            self.instructions_page = 1
            return
        
        if hasattr(self, 'start_button') and self.start_button.collidepoint(pos):
            self.game_state = LEVEL_SELECT
            return
    
    def draw_level_select_decorative_background(self):
        current_time = pygame.time.get_ticks()
        
        for y in range(SCREEN_HEIGHT):
            t = y / SCREEN_HEIGHT
            r = int(30 + 50 * t)
            g = int(50 + 80 * t)
            b = int(80 + 100 * t)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        import random
        random.seed(42)
        
        for _ in range(8):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(40, 80)
            alpha = random.randint(15, 35)
            self.draw_level_select_tree(x, y, size, alpha)
        
        for _ in range(6):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            width = random.randint(50, 120)
            height = random.randint(25, 45)
            self.draw_level_select_cloud(x, y, width, height)
        
        for _ in range(20):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            twinkle = int(math.sin(current_time / 500 + x) * 127 + 128)
            star_color = (
                min(255, 200 + twinkle // 4),
                min(255, 180 + twinkle // 3),
                min(255, 150 + twinkle // 2)
            )
            star_size = random.randint(2, 5)
            pygame.draw.circle(self.screen, star_color, (x, y), star_size)
    
    def draw_level_select_tree(self, x, y, size, alpha):
        trunk_height = size // 3
        trunk_width = size // 6
        canopy_size = size
        
        trunk_rect = pygame.Rect(x - trunk_width // 2, y, trunk_width, trunk_height)
        pygame.draw.rect(self.screen, (80 + alpha, 50 + alpha // 2, 30 + alpha // 2), trunk_rect)
        
        canopy_points = [
            (x, y - canopy_size),
            (x - canopy_size // 2, y),
            (x + canopy_size // 2, y)
        ]
        pygame.draw.polygon(self.screen, (30 + alpha, 100 + alpha // 2, 30 + alpha // 2), canopy_points)
    
    def draw_level_select_cloud(self, x, y, width, height):
        cloud_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        cloud_color = (255, 255, 255, 50)
        pygame.draw.ellipse(cloud_surf, cloud_color, (0, 0, width, height))
        self.screen.blit(cloud_surf, (x, y))
    
    def draw_fancy_star(self, screen, x, y, size, color, filled=True):
        points = [
            (x, y - size),
            (x + size * 0.3, y - size * 0.3),
            (x + size, y - size * 0.2),
            (x + size * 0.4, y + size * 0.2),
            (x + size * 0.6, y + size),
            (x, y + size * 0.5),
            (x - size * 0.6, y + size),
            (x - size * 0.4, y + size * 0.2),
            (x - size, y - size * 0.2),
            (x - size * 0.3, y - size * 0.3)
        ]
        if filled:
            pygame.draw.polygon(screen, color, points)
        else:
            pygame.draw.polygon(screen, color, points, 2)
    
    def draw_level_select(self):
        self.draw_level_select_decorative_background()
        
        current_time = pygame.time.get_ticks()
        
        title_pulse = int(math.sin(current_time / 500) * 5)
        title_bg = pygame.Rect(SCREEN_WIDTH // 2 - 230 - title_pulse, 30 - title_pulse, 460 + title_pulse * 2, 90 + title_pulse * 2)
        title_inner = pygame.Rect(SCREEN_WIDTH // 2 - 220, 40, 440, 70)
        
        pygame.draw.rect(self.screen, (50, 50, 80), title_bg, border_radius=15)
        pygame.draw.rect(self.screen, GOLD, title_bg, 4, border_radius=15)
        pygame.draw.rect(self.screen, (30, 30, 50), title_inner, border_radius=12)
        pygame.draw.rect(self.screen, (100, 100, 140), title_inner, 2, border_radius=12)
        
        title_text = self.font.render("选择关卡", True, GOLD)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 75))
        
        title_shadow = self.font.render("选择关卡", True, (100, 80, 0))
        self.screen.blit(title_shadow, (title_rect.x + 2, title_rect.y + 2))
        self.screen.blit(title_text, title_rect)
        
        info_bg = pygame.Rect(SCREEN_WIDTH // 2 - 170, 120, 340, 50)
        info_inner = pygame.Rect(SCREEN_WIDTH // 2 - 160, 125, 320, 40)
        
        pygame.draw.rect(self.screen, (40, 60, 80), info_bg, border_radius=10)
        pygame.draw.rect(self.screen, (80, 120, 160), info_inner, border_radius=8)
        pygame.draw.rect(self.screen, WHITE, info_inner, 1, border_radius=8)
        
        info_text = self.small_font.render(f"已解锁至第 {self.highest_unlocked_level} 关", True, WHITE)
        info_rect = info_text.get_rect(center=(SCREEN_WIDTH // 2, 145))
        self.screen.blit(info_text, info_rect)
        
        total_pages = (MAX_LEVELS + self.LEVELS_PER_PAGE - 1) // self.LEVELS_PER_PAGE
        page_text = self.small_font.render(f"第 {self.level_page}/{total_pages} 页", True, WHITE)
        page_rect = page_text.get_rect(center=(SCREEN_WIDTH // 2, 175))
        pygame.draw.rect(self.screen, (50, 50, 70), page_rect.inflate(20, 10), border_radius=5)
        self.screen.blit(page_text, page_rect)
        
        cols = 5
        btn_width = 130
        btn_height = 100
        btn_spacing = 25
        start_x = (SCREEN_WIDTH - (cols * (btn_width + btn_spacing) - btn_spacing)) // 2
        start_y = 230
        
        self.level_buttons = []
        mouse_pos = pygame.mouse.get_pos()
        
        start_level = (self.level_page - 1) * self.LEVELS_PER_PAGE + 1
        end_level = min(self.level_page * self.LEVELS_PER_PAGE, MAX_LEVELS)
        
        for level_num in range(start_level, end_level + 1):
            local_idx = level_num - start_level
            col = local_idx % cols
            row = local_idx // cols
            
            btn_x = start_x + col * (btn_width + btn_spacing)
            btn_y = start_y + row * (btn_height + btn_spacing)
            
            btn_rect = pygame.Rect(btn_x, btn_y, btn_width, btn_height)
            self.level_buttons.append({
                "rect": btn_rect,
                "level": level_num,
                "unlocked": level_num <= self.highest_unlocked_level
            })
            
            hovered = btn_rect.collidepoint(mouse_pos)
            hover_offset = 3 if hovered else 0
            
            if level_num <= self.highest_unlocked_level:
                shadow_rect = pygame.Rect(btn_x + 4, btn_y + 4, btn_width, btn_height)
                pygame.draw.rect(self.screen, (0, 0, 0, 50), shadow_rect, border_radius=12)
                
                if hovered:
                    gradient_colors = [(0, 150, 0), (0, 180, 0), (0, 200, 0)]
                elif level_num == self.highest_unlocked_level:
                    gradient_colors = [(200, 150, 0), (220, 180, 0), GOLD]
                else:
                    stars = self.get_level_stars(level_num)
                    if stars == 3:
                        gradient_colors = [(180, 140, 0), (200, 160, 0), (220, 180, 0)]
                    elif stars == 2:
                        gradient_colors = [(140, 120, 0), (160, 140, 0), (180, 160, 0)]
                    elif stars == 1:
                        gradient_colors = [(80, 80, 60), (100, 100, 80), (120, 120, 100)]
                    else:
                        gradient_colors = [(0, 100, 0), (0, 130, 0), (0, 160, 0)]
                
                for i, color in enumerate(gradient_colors):
                    line_y = btn_y + i * (btn_height // 3)
                    line_height = btn_height // 3 + 1
                    pygame.draw.rect(self.screen, color, 
                                   (btn_x, line_y, btn_width, line_height), 
                                   border_radius=12 if i == 0 else 0)
                
                inner_rect = pygame.Rect(btn_x + 3, btn_y + 3, btn_width - 6, btn_height - 6)
                pygame.draw.rect(self.screen, (0, 0, 0, 30), inner_rect, 2, border_radius=10)
                
                if hovered:
                    pygame.draw.rect(self.screen, GOLD, btn_rect, 3, border_radius=12)
                elif level_num == self.highest_unlocked_level:
                    glow_surf = pygame.Surface((btn_width + 10, btn_height + 10), pygame.SRCALPHA)
                    glow_rect = pygame.Rect(5, 5, btn_width, btn_height)
                    pygame.draw.rect(glow_surf, (255, 215, 0, 80), glow_rect, border_radius=12)
                    self.screen.blit(glow_surf, (btn_x - 5, btn_y - 5))
                    pygame.draw.rect(self.screen, GOLD, btn_rect, 2, border_radius=12)
                
                level_font = get_chinese_font(32)
                if level_num < 10:
                    display_num = str(level_num)
                else:
                    display_num = str(level_num)
                
                level_text = level_font.render(display_num, True, WHITE)
                level_text_rect = level_text.get_rect(center=(btn_x + btn_width // 2, btn_y + 30 - hover_offset))
                
                text_shadow = level_font.render(display_num, True, (0, 0, 0, 100))
                self.screen.blit(text_shadow, (level_text_rect.x + 1, level_text_rect.y + 1))
                self.screen.blit(level_text, level_text_rect)
                
                stars = self.get_level_stars(level_num)
                star_size = 14
                star_y = btn_y + btn_height - 22
                
                for i in range(3):
                    star_x = btn_x + 25 + i * 42
                    if i < stars:
                        self.draw_fancy_star(self.screen, star_x, star_y, star_size, GOLD, True)
                        self.draw_fancy_star(self.screen, star_x, star_y, star_size - 3, (255, 230, 100), True)
                    else:
                        self.draw_fancy_star(self.screen, star_x, star_y, star_size, GRAY, False)
            else:
                shadow_rect = pygame.Rect(btn_x + 3, btn_y + 3, btn_width, btn_height)
                pygame.draw.rect(self.screen, (0, 0, 0, 30), shadow_rect, border_radius=12)
                
                pygame.draw.rect(self.screen, (50, 50, 60), btn_rect, border_radius=12)
                pygame.draw.rect(self.screen, (80, 80, 90), btn_rect, 2, border_radius=12)
                
                inner_rect = pygame.Rect(btn_x + 10, btn_y + 10, btn_width - 20, btn_height - 20)
                pygame.draw.rect(self.screen, (40, 40, 50), inner_rect, border_radius=8)
                
                lock_font = get_chinese_font(28)
                lock_text = lock_font.render("🔒", True, GRAY)
                lock_text_rect = lock_text.get_rect(center=(btn_x + btn_width // 2, btn_y + btn_height // 2 - 5))
                self.screen.blit(lock_text, lock_text_rect)
                
                locked_text = self.tiny_font.render("未解锁", True, GRAY)
                locked_rect = locked_text.get_rect(center=(btn_x + btn_width // 2, btn_y + btn_height - 18))
                self.screen.blit(locked_text, locked_rect)
        
        self.prev_page_button = None
        self.next_page_button = None
        
        page_btn_width = 80
        page_btn_height = 40
        page_btn_y = SCREEN_HEIGHT - 120
        
        if self.level_page > 1:
            prev_rect = pygame.Rect(SCREEN_WIDTH // 2 - 180, page_btn_y, page_btn_width, page_btn_height)
            prev_hovered = prev_rect.collidepoint(mouse_pos)
            
            if prev_hovered:
                pygame.draw.rect(self.screen, (100, 100, 100), prev_rect, border_radius=8)
            else:
                pygame.draw.rect(self.screen, GRAY, prev_rect, border_radius=8)
            pygame.draw.rect(self.screen, WHITE, prev_rect, 2, border_radius=8)
            
            prev_text = self.small_font.render("上一页", True, WHITE)
            prev_text_rect = prev_text.get_rect(center=prev_rect.center)
            self.screen.blit(prev_text, prev_text_rect)
            self.prev_page_button = prev_rect
        
        if self.level_page < total_pages:
            next_rect = pygame.Rect(SCREEN_WIDTH // 2 + 100, page_btn_y, page_btn_width, page_btn_height)
            next_hovered = next_rect.collidepoint(mouse_pos)
            
            if next_hovered:
                pygame.draw.rect(self.screen, (100, 100, 100), next_rect, border_radius=8)
            else:
                pygame.draw.rect(self.screen, GRAY, next_rect, border_radius=8)
            pygame.draw.rect(self.screen, WHITE, next_rect, 2, border_radius=8)
            
            next_text = self.small_font.render("下一页", True, WHITE)
            next_text_rect = next_text.get_rect(center=next_rect.center)
            self.screen.blit(next_text, next_text_rect)
            self.next_page_button = next_rect
        
        back_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 60, 200, 50)
        back_hovered = back_rect.collidepoint(mouse_pos)
        
        if back_hovered:
            pygame.draw.rect(self.screen, (50, 100, 255), back_rect, border_radius=10)
        else:
            pygame.draw.rect(self.screen, BLUE, back_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, back_rect, 2, border_radius=10)
        
        back_text = self.font.render("返回", True, WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        self.back_button = back_rect
        
        pygame.display.flip()
    
    def handle_level_select_click(self, pos):
        if hasattr(self, 'back_button') and self.back_button.collidepoint(pos):
            self.game_state = MENU
            return
        
        if hasattr(self, 'prev_page_button') and self.prev_page_button and self.prev_page_button.collidepoint(pos):
            if self.level_page > 1:
                self.level_page -= 1
            return
        
        if hasattr(self, 'next_page_button') and self.next_page_button and self.next_page_button.collidepoint(pos):
            total_pages = (MAX_LEVELS + self.LEVELS_PER_PAGE - 1) // self.LEVELS_PER_PAGE
            if self.level_page < total_pages:
                self.level_page += 1
            return
        
        if hasattr(self, 'level_buttons'):
            for btn in self.level_buttons:
                if btn["rect"].collidepoint(pos) and btn["unlocked"]:
                    self.selected_level = btn["level"]
                    self.current_level = btn["level"]
                    self.reset_game()
                    self.current_level = btn["level"]
                    self.game_map.load_map(self.current_level)
                    self.game_state = PLAYING
                    return
    
    def handle_game_over_click(self, pos):
        if hasattr(self, 'restart_button') and self.restart_button.collidepoint(pos):
            self.reset_game()
            self.game_state = PLAYING
            return
        
        if hasattr(self, 'restart_button_victory') and self.restart_button_victory.collidepoint(pos):
            self.reset_game()
            self.game_state = PLAYING
            return
        
        if hasattr(self, 'menu_button_game_over') and self.menu_button_game_over.collidepoint(pos):
            self.game_state = MENU
            return
        
        if hasattr(self, 'menu_button_victory') and self.menu_button_victory.collidepoint(pos):
            self.game_state = MENU
            return
    
    def handle_playing_click(self, pos):
        if self.collect_gold(pos):
            return
        
        if self.selected_tower:
            if hasattr(self.ui, 'upgrade_button') and self.ui.upgrade_button and self.ui.upgrade_button.collidepoint(pos):
                upgrade_cost = self.selected_tower.get_upgrade_cost()
                if self.gold >= upgrade_cost:
                    if self.tower_manager.upgrade_tower(self.selected_tower):
                        self.gold -= upgrade_cost
                return
            
            if hasattr(self.ui, 'sell_button') and self.ui.sell_button and self.ui.sell_button.collidepoint(pos):
                self.gold += self.tower_manager.sell_tower(self.selected_tower)
                self.selected_tower = None
                return
        
        if pos[1] >= SCREEN_HEIGHT - UI_HEIGHT:
            self.ui.handle_click(pos)
            return
        
        grid_x = pos[0] // GRID_SIZE
        grid_y = pos[1] // GRID_SIZE
        
        dec = self.game_map.get_decoration_at(grid_x, grid_y)
        if dec and dec.get("attackable", False) and not dec.get("destroyed", False):
            if self.target_decoration == dec:
                self.target_decoration = None
            else:
                self.target_decoration = dec
            self.selected_tower = None
            self.selected_tower_type = None
            self.selected_trap_type = None
            self.targeted_enemy = None
            return
        
        clicked_enemy = None
        for enemy in self.enemy_spawner.enemies:
            enemy_dist = math.sqrt((enemy.x - pos[0]) ** 2 + (enemy.y - pos[1]) ** 2)
            if enemy_dist <= enemy.size + 5:
                clicked_enemy = enemy
                break
        
        if clicked_enemy:
            if self.targeted_enemy == clicked_enemy:
                self.targeted_enemy = None
            else:
                self.targeted_enemy = clicked_enemy
            self.selected_tower = None
            self.selected_tower_type = None
            self.selected_trap_type = None
            self.target_decoration = None
            return
        
        if self.targeted_enemy:
            self.targeted_enemy = None
        
        if self.target_decoration:
            self.target_decoration = None
        
        clicked_tower = self.tower_manager.get_tower_at(grid_x, grid_y)
        if clicked_tower:
            self.selected_tower = clicked_tower
            self.selected_tower_type = None
            self.selected_trap_type = None
            return
        
        if self.selected_tower_type:
            if self.tower_manager.place_tower(grid_x, grid_y, self.selected_tower_type, self.gold):
                tower_config = TOWER_TYPES[self.selected_tower_type]
                self.gold -= tower_config["cost"]
                self.total_towers_built += 1
                self.selected_tower_type = None
            return
        
        if self.selected_trap_type:
            if self.trap_manager.place_trap(grid_x, grid_y, self.selected_trap_type, self.gold):
                trap_config = TRAP_TYPES[self.selected_trap_type]
                self.gold -= trap_config["cost"]
                self.selected_trap_type = None
            return
        
        self.selected_tower = None
        self.selected_tower_type = None
        self.selected_trap_type = None
    
    def handle_right_click(self, pos):
        if pos[1] >= SCREEN_HEIGHT - UI_HEIGHT:
            self.inspected_enemy = None
            self.inspected_tower = None
            
            for btn in self.ui.tower_buttons:
                if btn["rect"].collidepoint(pos):
                    if self.inspected_tower_type == btn["type"]:
                        self.inspected_tower_type = None
                    else:
                        self.inspected_tower_type = btn["type"]
                    return
            
            self.inspected_tower_type = None
            return
        
        self.inspected_tower_type = None
        
        clicked_enemy = None
        for enemy in self.enemy_spawner.enemies:
            enemy_dist = math.sqrt((enemy.x - pos[0]) ** 2 + (enemy.y - pos[1]) ** 2)
            if enemy_dist <= enemy.size + 5:
                clicked_enemy = enemy
                break
        
        if clicked_enemy:
            if self.inspected_enemy == clicked_enemy:
                self.inspected_enemy = None
            else:
                self.inspected_enemy = clicked_enemy
            self.inspected_tower = None
            return
        
        clicked_tower = None
        grid_x = pos[0] // GRID_SIZE
        grid_y = pos[1] // GRID_SIZE
        for tower in self.tower_manager.towers:
            if tower.grid_x == grid_x and tower.grid_y == grid_y:
                clicked_tower = tower
                break
        
        if clicked_tower:
            if self.inspected_tower == clicked_tower:
                self.inspected_tower = None
            else:
                self.inspected_tower = clicked_tower
            self.inspected_enemy = None
        else:
            self.inspected_enemy = None
            self.inspected_tower = None
    
    def handle_level_complete_click(self, pos):
        if hasattr(self, 'level_complete_next_button') and self.level_complete_next_button:
            if self.level_complete_next_button.collidepoint(pos):
                if self.start_next_level():
                    self.lives = STARTING_LIVES
                    self.game_state = PLAYING
                return
        
        if hasattr(self, 'level_complete_confirm_button') and self.level_complete_confirm_button:
            if self.level_complete_confirm_button.collidepoint(pos):
                self.game_state = LEVEL_SELECT
                return
    
    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if self.game_state == MENU:
                            self.handle_menu_click(event.pos)
                        elif self.game_state == LEVEL_SELECT:
                            self.handle_level_select_click(event.pos)
                        elif self.game_state == PLAYING:
                            self.handle_playing_click(event.pos)
                        elif self.game_state == LEVEL_COMPLETE:
                            self.handle_level_complete_click(event.pos)
                        elif self.game_state in [GAME_OVER, VICTORY]:
                            self.handle_game_over_click(event.pos)
                    elif event.button == 3:
                        if self.game_state == PLAYING:
                            self.handle_right_click(event.pos)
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
                        elif event.key == pygame.K_s:
                            if self.save_game_state():
                                print("游戏已保存!")
            
            if self.game_state == MENU:
                self.draw_menu()
            elif self.game_state == LEVEL_SELECT:
                self.draw_level_select()
            elif self.game_state == PLAYING:
                self.update()
                self.draw()
            elif self.game_state == LEVEL_COMPLETE:
                self.draw_level_complete()
            elif self.game_state == GAME_OVER:
                self.draw_game_over()
            elif self.game_state == VICTORY:
                self.draw_victory()
            
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = TowerDefenseGame()
    game.run()
