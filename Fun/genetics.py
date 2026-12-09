import numpy as np
import config

from brain import Brain


# ==============================
# 두뇌 복제
# ==============================

def clone_brain(parent):

    child = Brain()

    child.weights1 = parent.weights1.copy()
    child.bias1 = parent.bias1.copy()

    child.weights2 = parent.weights2.copy()
    child.bias2 = parent.bias2.copy()

    return child


# ==============================
# 개별 유전자 돌연변이
# ==============================

def mutate_array(array):

    # 돌연변이가 발생할 위치 결정
    mask = np.random.random(
        array.shape
    ) < config.MUTATION_RATE

    # 돌연변이 변화량 생성
    noise = np.random.normal(
        0,
        config.MUTATION_STRENGTH,
        array.shape
    )

    # 선택된 유전자만 변경
    array += mask * noise

    return array


# ==============================
# 두뇌 돌연변이
# ==============================

def mutate_brain(brain):

    brain.weights1 = mutate_array(brain.weights1)
    brain.bias1 = mutate_array(brain.bias1)

    brain.weights2 = mutate_array(brain.weights2)
    brain.bias2 = mutate_array(brain.bias2)

    return brain


# ==============================
# 자식 두뇌 생성
# ==============================

def create_child_brain(parent):

    child = clone_brain(parent)

    child = mutate_brain(child)

    return child