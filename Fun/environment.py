import math
import config


# 시뮬레이션 환경 기본값
DEFAULT_ENVIRONMENT = {
    "WIDTH": config.WIDTH,
    "HEIGHT": config.HEIGHT,
    "FPS": config.FPS,

    "CREATURE_COUNT": config.CREATURE_COUNT,

    "MAX_ENERGY": config.MAX_ENERGY,
    "ENERGY_CONSUMPTION": config.ENERGY_CONSUMPTION,

    "FOOD_COUNT": config.FOOD_COUNT,
    "FOOD_ENERGY": config.FOOD_ENERGY,
    "FOOD_SPAWN_INTERVAL": config.FOOD_SPAWN_INTERVAL,

    "VISION_RANGE": config.VISION_RANGE,
    "VISION_ANGLE": config.VISION_ANGLE,

    "PARENT_COUNT": config.PARENT_COUNT,
    "MUTATION_RATE": config.MUTATION_RATE,
    "MUTATION_STRENGTH": config.MUTATION_STRENGTH,

    "GENERATION_TIME": config.GENERATION_TIME,
    "SURVIVAL_REWARD": config.SURVIVAL_REWARD
}


class Environment:

    def __init__(self, values=None):

        self.values = DEFAULT_ENVIRONMENT.copy()

        if values is not None:
            self.update(values)


    # 특정 환경 설정 가져오기
    def get(self, key):

        if key not in self.values:
            raise KeyError(f"Unknown environment setting: {key}")

        return self.values[key]


    # 특정 환경 설정 변경
    def set(self, key, value):

        self.update({key: value})


    # 여러 환경 설정 변경
    def update(self, values):

        new_values = self.values.copy()

        for key, value in values.items():

            if key not in DEFAULT_ENVIRONMENT:
                raise KeyError(
                    f"Unknown environment setting: {key}"
                )

            if not self.validate(key, value):
                raise ValueError(
                    f"Invalid environment setting: {key} = {value}"
                )

            new_values[key] = value

        # 부모 개체 수가 전체 개체 수보다 많으면 안 됨
        if (
            new_values["PARENT_COUNT"]
            > new_values["CREATURE_COUNT"]
        ):
            raise ValueError(
                "PARENT_COUNT cannot exceed CREATURE_COUNT"
            )

        self.values = new_values


    # 전체 환경 설정 가져오기
    def get_all(self):

        return self.values.copy()


    # 기본 환경 설정 가져오기
    def get_defaults(self):

        return DEFAULT_ENVIRONMENT.copy()


    # 환경 설정 초기화
    def reset(self):

        self.values = DEFAULT_ENVIRONMENT.copy()


    # 현재 환경 설정을 config에 적용
    def apply(self):

        for key, value in self.values.items():

            setattr(config, key, value)

        # 기존 변수와 새로운 변수 동기화
        config.MAP_WIDTH = self.values["WIDTH"]
        config.MAP_HEIGHT = self.values["HEIGHT"]

        config.SIMULATION_TPS = self.values["FPS"]

        config.FIXED_DT = (
            1.0 / config.SIMULATION_TPS
        )


    # 환경 설정 유효성 검사
    def validate(self, key, value):

        if key not in DEFAULT_ENVIRONMENT:
            return False

        # 세대 제한시간
        if key == "GENERATION_TIME":

            if value is None:
                return True

            return (
                type(value) is int
                and value in config.GENERATION_TIME_OPTIONS
            )

        # 정수형 설정
        integer_keys = (
            "WIDTH",
            "HEIGHT",
            "FPS",
            "CREATURE_COUNT",
            "FOOD_COUNT",
            "PARENT_COUNT"
        )

        if key in integer_keys:

            if type(value) is not int:
                return False

        else:

            if type(value) not in (int, float):
                return False

            if not math.isfinite(value):
                return False

        # 맵 크기
        if key == "WIDTH":
            return 200 <= value <= 10000

        if key == "HEIGHT":
            return 200 <= value <= 10000

        # 시뮬레이션 연산 주기
        if key == "FPS":
            return 15 <= value <= 240

        # 개체 수
        if key == "CREATURE_COUNT":
            return 1 <= value <= 1000

        # 에너지
        if key == "MAX_ENERGY":
            return 1 <= value <= 10000

        if key == "ENERGY_CONSUMPTION":
            return 0.01 <= value <= 1000

        # 먹이
        if key == "FOOD_COUNT":
            return 1 <= value <= 10000

        if key == "FOOD_ENERGY":
            return 0.01 <= value <= 10000

        if key == "FOOD_SPAWN_INTERVAL":
            return 0.01 <= value <= 3600

        # 시야
        if key == "VISION_RANGE":
            return 1 <= value <= 10000

        if key == "VISION_ANGLE":
            return 1 <= value <= 360

        # 진화
        if key == "PARENT_COUNT":
            return 1 <= value <= 1000

        if key == "MUTATION_RATE":
            return 0 <= value <= 1

        if key == "MUTATION_STRENGTH":
            return 0 <= value <= 10

        # 생존 보상
        if key == "SURVIVAL_REWARD":
            return 0 <= value <= 100

        return False