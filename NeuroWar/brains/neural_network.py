from copy import deepcopy
from dataclasses import dataclass
from math import hypot, sqrt

import numpy as np
from numpy.random import Generator
from numpy.typing import ArrayLike


INPUT_SIZE = 8
HIDDEN_SIZE = 8
OUTPUT_SIZE = 3


# 이동 방향과 공격 의사를 담는 신경망의 출력을 정의한다.
@dataclass(frozen=True)
class NeuralDecision:
    move_x: float
    move_y: float
    attack: bool


# 감지값 8개를 받아 세 행동 신호를 만드는 순전파 신경망이다.
class NeuralNetwork:
    # 난수로 가중치를 초기화하고, 편향은 0으로 시작한다.
    def __init__(self, *, seed: int | None = None) -> None:
        rng = np.random.default_rng(seed)
        self.input_weights = rng.normal(
            scale=1 / sqrt(INPUT_SIZE), size=(INPUT_SIZE, HIDDEN_SIZE),
        )
        self.hidden_bias = np.zeros(HIDDEN_SIZE)
        self.output_weights = rng.normal(
            scale=1 / sqrt(HIDDEN_SIZE), size=(HIDDEN_SIZE, OUTPUT_SIZE),
        )
        self.output_bias = np.zeros(OUTPUT_SIZE)

    # 기존 가중치와 편향을 유지한 채 복사본의 일부에 정규분포 변이를 더한다.
    def mutated_copy(self, rng: Generator, rate: float, strength: float) -> "NeuralNetwork":
        candidate = deepcopy(self)
        for parameters in (
            candidate.input_weights, candidate.hidden_bias,
            candidate.output_weights, candidate.output_bias,
        ):
            mask = rng.random(parameters.shape) < rate
            parameters[mask] += rng.normal(scale=strength, size=int(mask.sum()))
        return candidate

    # 감지값을 두 층에 통과시키고 이동 방향과 공격 여부로 변환한다.
    def predict(self, observation: ArrayLike) -> NeuralDecision:
        inputs = np.asarray(observation, dtype=float)
        if inputs.shape != (INPUT_SIZE,) or not np.isfinite(inputs).all():
            raise ValueError("Expected eight finite observation values.")

        hidden = np.tanh(inputs @ self.input_weights + self.hidden_bias)
        move_x, move_y, attack_signal = hidden @ self.output_weights + self.output_bias
        x, y = float(np.tanh(move_x)), float(np.tanh(move_y))
        scale = max(1.0, hypot(x, y))
        return NeuralDecision(x / scale, y / scale, bool(attack_signal > 0))
