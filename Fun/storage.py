import json
import re
import numpy as np
import config

from pathlib import Path
from datetime import datetime

from brain import Brain
from environment import Environment


# 저장 폴더 경로
SAVE_ROOT = (
    Path(__file__).resolve().parent
    / config.SAVE_DIRECTORY
)


# ==============================
# 저장 파일 경로
# ==============================

def get_save_path(save_name):

    if not re.fullmatch(
        r"[a-zA-Z0-9가-힣_-]{1,60}",
        save_name
    ):
        raise ValueError("Invalid save name")

    return SAVE_ROOT / save_name / "checkpoint.json"


# ==============================
# 두뇌를 저장 가능한 데이터로 변환
# ==============================

def serialize_brain(brain):

    return {
        "input_size": brain.input_size,
        "hidden_size": brain.hidden_size,
        "output_size": brain.output_size,

        "weights1": brain.weights1.tolist(),
        "bias1": brain.bias1.tolist(),

        "weights2": brain.weights2.tolist(),
        "bias2": brain.bias2.tolist()
    }


# ==============================
# 저장 데이터에서 두뇌 복원
# ==============================

def deserialize_brain(data):

    brain = Brain()

    if (
        data["input_size"] != brain.input_size
        or data["hidden_size"] != brain.hidden_size
        or data["output_size"] != brain.output_size
    ):
        raise ValueError("Incompatible brain structure")

    for name in [
        "weights1",
        "bias1",
        "weights2",
        "bias2"
    ]:

        array = np.array(
            data[name],
            dtype=float
        )

        if array.shape != getattr(brain, name).shape:
            raise ValueError(
                f"Invalid brain array: {name}"
            )

        if not np.isfinite(array).all():
            raise ValueError(
                f"Invalid brain values: {name}"
            )

        setattr(brain, name, array)

    return brain


# ==============================
# 학습 환경 정보
# ==============================

def get_environment():

    return {
        "WIDTH": config.WIDTH,
        "HEIGHT": config.HEIGHT,
        "FPS": config.FPS,

        "CREATURE_COUNT": config.CREATURE_COUNT,
        "FOOD_COUNT": config.FOOD_COUNT,

        "MAX_ENERGY": config.MAX_ENERGY,
        "ENERGY_CONSUMPTION": config.ENERGY_CONSUMPTION,

        "FOOD_ENERGY": config.FOOD_ENERGY,
        "FOOD_SPAWN_INTERVAL": config.FOOD_SPAWN_INTERVAL,

        "VISION_RANGE": config.VISION_RANGE,
        "VISION_ANGLE": config.VISION_ANGLE,

        "SURVIVAL_REWARD": config.SURVIVAL_REWARD,

        "PARENT_COUNT": config.PARENT_COUNT,
        "MUTATION_RATE": config.MUTATION_RATE,
        "MUTATION_STRENGTH": config.MUTATION_STRENGTH,

        "GENERATION_TIME": config.GENERATION_TIME
    }


# ==============================
# 시뮬레이션 저장
# ==============================

def save_simulation(
    save_name,
    evolution,
    population
):

    path = get_save_path(save_name)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    data = {

        "save_version": config.SAVE_VERSION,
        "brain_version": config.BRAIN_VERSION,

        "save_name": save_name,

        "saved_at": datetime.now().isoformat(),

        "generation": evolution.generation,

        "best_score": evolution.best_score,
        "last_best_score": evolution.last_best_score,

        "environment": get_environment(),

        "history": evolution.history,

        "population": [
            serialize_brain(creature.brain)
            for creature in population
        ]
    }

    # 임시 파일에 먼저 저장
    temp_path = path.with_suffix(".tmp")

    with open(
        temp_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            allow_nan=False
        )

    # 저장 완료 후 기존 파일 교체
    temp_path.replace(path)

    return path


# ==============================
# 시뮬레이션 불러오기
# ==============================
def read_checkpoint(save_name):

    path = get_save_path(save_name)

    if not path.exists():
        raise FileNotFoundError(path)

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if data["save_version"] != config.SAVE_VERSION:
        raise ValueError("Incompatible save version")

    if data["brain_version"] != config.BRAIN_VERSION:
        raise ValueError("Incompatible brain version")

    return data


def load_environment(save_name):

    data = read_checkpoint(save_name)

    environment_data = data["environment"]

    if not isinstance(environment_data, dict):
        raise ValueError("Invalid environment data")

    if set(environment_data) != set(
        Environment().get_defaults()
    ):
        raise ValueError("Incompatible environment settings")

    return Environment(environment_data)

def load_simulation(save_name):

    data = read_checkpoint(save_name)

    environment_data = data["environment"]

    if not isinstance(environment_data, dict):
        raise ValueError("Invalid environment data")

    if set(environment_data) != set(
        Environment().get_defaults()
    ):
        raise ValueError("Incompatible environment settings")

    # 저장된 환경 설정 복원 준비
    environment = Environment(environment_data)

    # 저장된 신경망 복원
    brains = [
        deserialize_brain(brain_data)
        for brain_data in data["population"]
    ]

    # 저장된 환경 기준으로 개체 수 검사
    if len(brains) != environment.get("CREATURE_COUNT"):
        raise ValueError("Invalid population size")

    # 검증 완료 후 환경 적용
    environment.apply()

    return data, brains

# ==============================
# 저장 데이터 존재 여부
# ==============================

def save_exists(save_name):

    return get_save_path(save_name).exists()


# ==============================
# 저장 목록 조회
# ==============================

def list_saves():

    if not SAVE_ROOT.exists():
        return []

    saves = []

    for folder in SAVE_ROOT.iterdir():

        if not folder.is_dir():
            continue

        path = folder / "checkpoint.json"

        if not path.exists():
            continue

        try:

            with open(
                path,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            saves.append({
                "save_name": data["save_name"],
                "generation": data["generation"],
                "best_score": data["best_score"],
                "saved_at": data["saved_at"]
            })

        except (
            OSError,
            ValueError,
            KeyError
        ):

            continue

    return sorted(
        saves,
        key=lambda item: item["saved_at"],
        reverse=True
    )