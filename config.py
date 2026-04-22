import pygame

# 游戏窗口设置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 850
UI_HEIGHT = 120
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

# 游戏状态
MENU = 0
PLAYING = 1
PAUSED = 2
GAME_OVER = 3
VICTORY = 4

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
        "name": "第一关",
        "waves": 5,
        "gold_bonus": 100
    },
    2: {
        "name": "第二关",
        "waves": 10,
        "gold_bonus": 200
    }
}
MAX_LEVELS = 2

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
