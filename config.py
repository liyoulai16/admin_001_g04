import pygame

# 游戏窗口设置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 900
UI_HEIGHT = 200
FPS = 60
TITLE = "塔防策略游戏"

# 网格设置
GRID_SIZE = 40
GRID_COLS = SCREEN_WIDTH // GRID_SIZE
GRID_ROWS = (SCREEN_HEIGHT - UI_HEIGHT) // GRID_SIZE

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
CYAN = (0, 255, 255)

# 地图美化颜色
GRASS_GREEN = (76, 153, 0)
GRASS_GREEN_DARK = (60, 120, 0)
GRASS_GREEN_LIGHT = (102, 178, 51)
GRASS_GREEN_SOFT = (85, 160, 40)
GRASS_GREEN_SOFT_DARK = (70, 130, 30)
GRASS_GREEN_SOFT_LIGHT = (115, 190, 60)

PATH_BROWN = (153, 102, 51)
PATH_BROWN_LIGHT = (178, 127, 76)
PATH_BROWN_DARK = (102, 68, 34)
PATH_BROWN_SOFT = (160, 115, 70)
PATH_BROWN_SOFT_LIGHT = (185, 145, 100)
PATH_BROWN_SOFT_DARK = (120, 85, 50)

START_GREEN = (0, 204, 0)
END_RED = (204, 0, 0)
WATER_BLUE = (51, 153, 255)
WATER_BLUE_LIGHT = (100, 180, 255)
WATER_BLUE_DARK = (30, 120, 200)
WATER_CYAN = (100, 220, 255)

TREE_TRUNK_BROWN = (120, 70, 30)
TREE_TRUNK_BROWN_LIGHT = (140, 90, 50)
TREE_CANOPY_GREEN = (40, 140, 40)
TREE_CANOPY_GREEN_LIGHT = (60, 170, 60)
TREE_CANOPY_GREEN_DARK = (30, 110, 30)

BUSH_GREEN = (50, 130, 50)
BUSH_GREEN_LIGHT = (70, 160, 70)
BUSH_GREEN_DARK = (35, 100, 35)

ROCK_GRAY = (110, 110, 115)
ROCK_GRAY_LIGHT = (140, 140, 145)
ROCK_GRAY_DARK = (80, 80, 85)

# 额外颜色
PINK = (255, 192, 203)
DARK_PINK = (255, 105, 180)
GOLD = (255, 215, 0)
DARK_GOLD = (218, 165, 32)
LIME = (0, 255, 0)
DARK_LIME = (0, 200, 0)
MAGENTA = (255, 0, 255)
DARK_MAGENTA = (139, 0, 139)
DARK_GREEN = (0, 100, 0)

# 游戏状态
MENU = 0
PLAYING = 1
PAUSED = 2
GAME_OVER = 3
VICTORY = 4
LEVEL_SELECT = 5
LEVEL_COMPLETE = 6

# 元素类型
ELEMENT_FIRE = "fire"
ELEMENT_WATER = "water"
ELEMENT_EARTH = "earth"
ELEMENT_AIR = "air"

# 元素克制关系
ELEMENT_ADVANTAGE = {
    ELEMENT_FIRE: ELEMENT_EARTH,
    ELEMENT_WATER: ELEMENT_FIRE,
    ELEMENT_EARTH: ELEMENT_AIR,
    ELEMENT_AIR: ELEMENT_WATER
}

ELEMENT_DISADVANTAGE = {
    ELEMENT_FIRE: ELEMENT_WATER,
    ELEMENT_WATER: ELEMENT_AIR,
    ELEMENT_EARTH: ELEMENT_FIRE,
    ELEMENT_AIR: ELEMENT_EARTH
}

# 元素颜色
ELEMENT_COLORS = {
    ELEMENT_FIRE: RED,
    ELEMENT_WATER: BLUE,
    ELEMENT_EARTH: BROWN,
    ELEMENT_AIR: CYAN
}

# 初始游戏状态
STARTING_GOLD = 200
STARTING_LIVES = 20
STARTING_WAVE = 1

# 波次配置
MAX_WAVES = 20
WAVE_INTERVAL = 5000
ENEMY_SPAWN_INTERVAL = 1000

# 关卡配置
LEVELS = {
    1: {
        "waves": 5,
        "gold_bonus": 100,
        "unlocked_towers": ["arrow"]
    },
    2: {
        "waves": 8,
        "gold_bonus": 150,
        "unlocked_towers": ["arrow", "fire", "water"]
    },
    3: {
        "waves": 10,
        "gold_bonus": 200,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air"]
    },
    4: {
        "waves": 12,
        "gold_bonus": 250,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air", "ice"]
    },
    5: {
        "waves": 15,
        "gold_bonus": 300,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air", "ice", "poison"]
    },
    6: {
        "waves": 18,
        "gold_bonus": 350,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air", "ice", "poison", "sun"]
    },
    7: {
        "waves": 20,
        "gold_bonus": 400,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air", "ice", "poison", "sun", "cannon", "multi"]
    },
    8: {
        "waves": 22,
        "gold_bonus": 450,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air", "ice", "poison", "sun", "cannon", "multi", "crystal"]
    },
    9: {
        "waves": 25,
        "gold_bonus": 500,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air", "ice", "poison", "sun", "cannon", "multi", "crystal", "laser"]
    },
    10: {
        "waves": 30,
        "gold_bonus": 1000,
        "unlocked_towers": ["arrow", "fire", "water", "earth", "air", "ice", "poison", "sun", "cannon", "multi", "crystal", "laser"]
    }
}
MAX_LEVELS = 10

# 星级评价配置
STAR_RATINGS = {
    3: 0.8,  # 剩余血量>=80% 得3星
    2: 0.5,  # 剩余血量>=50% 得2星
    1: 0.2   # 剩余血量>=20% 得1星
}

# 游戏速度配置
GAME_SPEEDS = {
    "normal": 1.0,
    "double": 2.0
}
DEFAULT_SPEED = 1.0

# 塔类型配置
TOWER_TYPES = {
    "arrow": {
        "name": "箭塔",
        "cost": 50,
        "damage": 10,
        "range": 120,
        "fire_rate": 1000,
        "element": None,
        "color": BROWN,
        "icon_shape": "arrow",
        "upgrade_cost": 30,
        "damage_upgrade": 5,
        "range_upgrade": 10
    },
    "fire": {
        "name": "火焰塔",
        "cost": 100,
        "damage": 15,
        "range": 100,
        "fire_rate": 1500,
        "element": ELEMENT_FIRE,
        "color": RED,
        "icon_shape": "fire",
        "upgrade_cost": 50,
        "damage_upgrade": 8,
        "range_upgrade": 8
    },
    "water": {
        "name": "寒冰塔",
        "cost": 100,
        "damage": 12,
        "range": 110,
        "fire_rate": 1200,
        "element": ELEMENT_WATER,
        "color": BLUE,
        "icon_shape": "water",
        "upgrade_cost": 50,
        "damage_upgrade": 6,
        "range_upgrade": 10,
        "slow_effect": 0.5,
        "slow_duration": 2000
    },
    "earth": {
        "name": "岩石塔",
        "cost": 120,
        "damage": 20,
        "range": 90,
        "fire_rate": 2000,
        "element": ELEMENT_EARTH,
        "color": BROWN,
        "icon_shape": "earth",
        "upgrade_cost": 60,
        "damage_upgrade": 10,
        "range_upgrade": 5
    },
    "air": {
        "name": "雷电塔",
        "cost": 150,
        "damage": 25,
        "range": 130,
        "fire_rate": 2500,
        "element": ELEMENT_AIR,
        "color": CYAN,
        "icon_shape": "lightning",
        "upgrade_cost": 75,
        "damage_upgrade": 12,
        "range_upgrade": 15,
        "chain_count": 2
    },
    "laser": {
        "name": "激光塔",
        "cost": 200,
        "damage": 40,
        "range": 150,
        "fire_rate": 3000,
        "element": None,
        "color": RED,
        "icon_shape": "laser",
        "upgrade_cost": 100,
        "damage_upgrade": 20,
        "range_upgrade": 10,
        "pierce": True
    },
    "poison": {
        "name": "毒塔",
        "cost": 180,
        "damage": 8,
        "range": 110,
        "fire_rate": 1200,
        "element": None,
        "color": DARK_GREEN,
        "icon_shape": "poison",
        "upgrade_cost": 90,
        "damage_upgrade": 4,
        "range_upgrade": 8,
        "poison_damage": 5,
        "poison_duration": 3000
    },
    "multi": {
        "name": "多重箭塔",
        "cost": 160,
        "damage": 8,
        "range": 120,
        "fire_rate": 800,
        "element": None,
        "color": GOLD,
        "icon_shape": "multi",
        "upgrade_cost": 80,
        "damage_upgrade": 4,
        "range_upgrade": 10,
        "arrow_count": 3
    },
    "ice": {
        "name": "冰冻塔",
        "cost": 140,
        "damage": 10,
        "range": 100,
        "fire_rate": 1000,
        "element": ELEMENT_WATER,
        "color": (100, 200, 255),
        "icon_shape": "ice",
        "upgrade_cost": 70,
        "damage_upgrade": 5,
        "range_upgrade": 8,
        "slow_effect": 0.3,
        "slow_duration": 4000
    },
    "sun": {
        "name": "太阳塔",
        "cost": 250,
        "damage": 15,
        "range": 80,
        "fire_rate": 500,
        "element": ELEMENT_FIRE,
        "color": YELLOW,
        "icon_shape": "sun",
        "upgrade_cost": 125,
        "damage_upgrade": 8,
        "range_upgrade": 5,
        "aoe_radius": 60
    },
    "crystal": {
        "name": "水晶塔",
        "cost": 220,
        "damage": 30,
        "range": 140,
        "fire_rate": 1800,
        "element": None,
        "color": PURPLE,
        "icon_shape": "crystal",
        "upgrade_cost": 110,
        "damage_upgrade": 15,
        "range_upgrade": 12
    },
    "cannon": {
        "name": "炮塔",
        "cost": 190,
        "damage": 35,
        "range": 100,
        "fire_rate": 2200,
        "element": ELEMENT_EARTH,
        "color": DARK_GRAY,
        "icon_shape": "cannon",
        "upgrade_cost": 95,
        "damage_upgrade": 18,
        "range_upgrade": 6,
        "splash_radius": 50,
        "splash_damage": 0.5
    }
}

# 敌人类型配置
ENEMY_TYPES = {
    "basic": {
        "name": "小兵",
        "health": 50,
        "speed": 1,
        "gold": 10,
        "element": None,
        "color": GREEN,
        "size": 16
    },
    "fast": {
        "name": "斥候",
        "health": 30,
        "speed": 2,
        "gold": 15,
        "element": None,
        "color": YELLOW,
        "size": 12
    },
    "tank": {
        "name": "重甲",
        "health": 150,
        "speed": 0.5,
        "gold": 25,
        "element": None,
        "color": PURPLE,
        "size": 20
    },
    "fire": {
        "name": "火焰怪",
        "health": 80,
        "speed": 1.2,
        "gold": 20,
        "element": ELEMENT_FIRE,
        "color": RED,
        "size": 18
    },
    "water": {
        "name": "水元素",
        "health": 70,
        "speed": 1.3,
        "gold": 20,
        "element": ELEMENT_WATER,
        "color": BLUE,
        "size": 17
    },
    "earth": {
        "name": "石巨人",
        "health": 200,
        "speed": 0.4,
        "gold": 35,
        "element": ELEMENT_EARTH,
        "color": BROWN,
        "size": 22
    },
    "air": {
        "name": "风灵",
        "health": 60,
        "speed": 2.5,
        "gold": 30,
        "element": ELEMENT_AIR,
        "color": CYAN,
        "size": 14
    },
    "boss": {
        "name": "BOSS",
        "health": 500,
        "speed": 0.3,
        "gold": 100,
        "element": None,
        "color": ORANGE,
        "size": 30
    }
}

# 波次敌人配置模板
WAVE_TEMPLATES = {
    1: [("basic", 5)],
    2: [("basic", 8)],
    3: [("basic", 5), ("fast", 3)],
    4: [("basic", 6), ("fast", 4)],
    5: [("basic", 5), ("fast", 3), ("tank", 2)],
    6: [("fire", 5), ("basic", 5)],
    7: [("water", 5), ("fast", 5)],
    8: [("earth", 3), ("tank", 3), ("basic", 5)],
    9: [("air", 5), ("fast", 5)],
    10: [("fire", 5), ("water", 5), ("earth", 3), ("air", 3)],
    11: [("basic", 10), ("fast", 8), ("tank", 3)],
    12: [("fire", 8), ("water", 8)],
    13: [("earth", 5), ("tank", 5)],
    14: [("air", 10), ("fast", 10)],
    15: [("fire", 6), ("water", 6), ("earth", 4), ("air", 4), ("tank", 3)],
    16: [("basic", 15), ("fast", 10), ("tank", 5)],
    17: [("fire", 10), ("water", 10), ("earth", 6), ("air", 6)],
    18: [("tank", 10), ("earth", 8)],
    19: [("fast", 20), ("air", 10)],
    20: [("boss", 1), ("fire", 5), ("water", 5), ("earth", 5), ("air", 5)]
}

# 技能配置
SKILLS = {
    "freeze": {
        "name": "全场冰冻",
        "cost": 100,
        "cooldown": 30000,
        "duration": 3000,
        "color": BLUE
    },
    "meteor": {
        "name": "流星雨",
        "cost": 150,
        "cooldown": 45000,
        "damage": 50,
        "radius": 100,
        "color": ORANGE
    },
    "gold_rush": {
        "name": "金币雨",
        "cost": 50,
        "cooldown": 60000,
        "gold_bonus": 100,
        "color": YELLOW
    }
}

# 陷阱配置
TRAP_TYPES = {
    "spike": {
        "name": "尖刺陷阱",
        "cost": 30,
        "damage": 20,
        "duration": 5000,
        "color": GRAY
    },
    "slow": {
        "name": "减速陷阱",
        "cost": 40,
        "slow_amount": 0.3,
        "duration": 10000,
        "color": PURPLE
    }
}

# 装饰物配置（可攻击）
DECORATION_CONFIG = {
    "tree": {
        "name": "树木",
        "health": 50,
        "gold_reward": 20,
        "attackable": True
    },
    "rock": {
        "name": "石头",
        "health": 80,
        "gold_reward": 30,
        "attackable": True
    },
    "bush": {
        "name": "灌木",
        "health": 0,
        "gold_reward": 0,
        "attackable": False
    },
    "flower": {
        "name": "花朵",
        "health": 0,
        "gold_reward": 0,
        "attackable": False
    }
}
