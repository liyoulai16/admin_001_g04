import pygame
import math
from config import *


class SkillManager:
    def __init__(self):
        self.cooldowns = {}
        self.active_effects = []
    
    def use_skill(self, skill_type, current_time, gold, game):
        config = SKILLS.get(skill_type)
        if not config:
            return False
        
        if skill_type in self.cooldowns:
            if current_time < self.cooldowns[skill_type]:
                return False
        
        if gold < config["cost"]:
            return False
        
        game.gold -= config["cost"]
        self.cooldowns[skill_type] = current_time + config["cooldown"]
        
        self.activate_skill(skill_type, current_time, game)
        
        return True
    
    def activate_skill(self, skill_type, current_time, game):
        if skill_type == "freeze":
            self.active_effects.append({
                "type": "freeze",
                "end_time": current_time + SKILLS["freeze"]["duration"],
                "slow_amount": 0.01
            })
        elif skill_type == "meteor":
            for enemy in game.enemy_spawner.enemies:
                enemy.take_damage(SKILLS["meteor"]["damage"])
        elif skill_type == "gold_rush":
            game.gold += SKILLS["gold_rush"]["gold_bonus"]
    
    def get_cooldown_remaining(self, skill_type, current_time):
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
