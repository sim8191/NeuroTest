# ==============================
# 시뮬레이션 맵 설정
# ==============================

MAP_WIDTH = 1000
MAP_HEIGHT = 700


# ==============================
# 시뮬레이션 연산 설정
# ==============================

SIMULATION_TPS = 60

FIXED_DT = 1.0 / SIMULATION_TPS


# ==============================
# 기존 코드 호환 설정
# ==============================

WIDTH = MAP_WIDTH
HEIGHT = MAP_HEIGHT

FPS = SIMULATION_TPS


# ==============================
# 개체 설정
# ==============================

CREATURE_COUNT = 20

MAX_ENERGY = 100

ENERGY_CONSUMPTION = 5


# ==============================
# 먹이 설정
# ==============================

FOOD_COUNT = 100

FOOD_ENERGY = 25

FOOD_SPAWN_INTERVAL = 0.5


# ==============================
# 개체 시야 설정
# ==============================

VISION_RANGE = 120

VISION_ANGLE = 240


# ==============================
# 진화 설정
# ==============================

PARENT_COUNT = 5

MUTATION_RATE = 0.1

MUTATION_STRENGTH = 0.2

GENERATION_TIME_OPTIONS = [
    60,
    120,
    180,
    240,
    300,
    360,
    None
]
GENERATION_TIME = 60

SURVIVAL_REWARD = 0.5


# ==============================
# 시뮬레이션 배속 설정
# ==============================

SIMULATION_SPEEDS = [
    1,
    2,
    5,
    10,
    50
]

DEFAULT_SPEED_INDEX = 0


# ==============================
# 화면 표시 설정
# 추후 app_settings.py와 연결
# ==============================

SHOW_VISION = True

SHOW_SCORE = True

SHOW_ENERGY = True

SHOW_TRAIL = False

SHOW_STATISTICS = True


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
# 저장 설정
# 추후 app_settings.py와 연결
# ==============================

SAVE_DIRECTORY = "saves"

AUTO_SAVE = True

AUTO_SAVE_INTERVAL = 1

BACKUP_COUNT = 3

DEFAULT_SAVE_NAME = "experiment_001"


# ==============================
# 데이터 호환 버전
# ==============================

SAVE_VERSION = 1

BRAIN_VERSION = 1