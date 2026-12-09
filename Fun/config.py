# ==============================
# 화면 설정
# ==============================

WIDTH = 1000
HEIGHT = 700
FPS = 60

# ==============================
# 생존 설정
# ==============================

MAX_ENERGY = 100
ENERGY_CONSUMPTION = 5
FOOD_ENERGY = 25
FOOD_SPAWN_INTERVAL = 0.5

# ==============================
# 시야 설정
# ==============================

VISION_RANGE = 120
VISION_ANGLE = 240
SHOW_VISION = True

# ==============================
# 개체 수 설정
# ==============================

CREATURE_COUNT = 20
FOOD_COUNT = 100

# ==============================
# 색상 설정
# ==============================

BACKGROUND_COLOR = (20, 25, 30)
CREATURE_COLOR = (70, 150, 255)
FOOD_COLOR = (70, 220, 100)
VISION_COLOR = (45, 65, 85)
TARGET_COLOR = (220, 190, 70)
WHITE = (255, 255, 255)

# ==============================
# 진화 시스템 설정
# ==============================

PARENT_COUNT = 5
MUTATION_RATE = 0.1
MUTATION_STRENGTH = 0.2

GENERATION_TIME = 60

# ==============================
# 생존 보상 설정
# ==============================

SURVIVAL_REWARD = 0.5

# ==============================
# 시뮬레이션 속도 설정
# ==============================

SIMULATION_SPEEDS = [1, 2, 5, 10, 50]
DEFAULT_SPEED_INDEX = 0

# ==============================
# 저장 시스템 설정
# ==============================

SAVE_DIRECTORY = "saves"

SAVE_VERSION = 1
BRAIN_VERSION = 1

AUTO_SAVE = True

DEFAULT_SAVE_NAME = "experiment_001"