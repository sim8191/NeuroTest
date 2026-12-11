from dataclasses import dataclass
from statistics import fmean

import numpy as np

from brains.neural_network import NeuralDecision, NeuralNetwork
from settings.simulation_config import MAP_HEIGHT, MAP_WIDTH, SIMULATION_TPS
from settings.training_config import MUTATION_RATE, MUTATION_STRENGTH
from simulation import Simulation


UNIT_TYPE = "infantry"
TRAINEE_ID = f"A:{UNIT_TYPE}"
OPPONENT_ID = f"B:{UNIT_TYPE}"
TRIAL_TICK_LIMIT = 12 * SIMULATION_TPS
TRIAL_PLAN = (
    ("incumbent", "left"), ("incumbent", "right"),
    ("candidate", "left"), ("candidate", "right"),
)
FIXED_OPPONENT_ACTION = NeuralDecision(0.0, 0.0, True)


# 한 평가 경기에서 사용한 신경망과 양쪽 체력, 유효 피해를 기록한다.
@dataclass(frozen=True)
class TrialResult:
    model: str
    side: str
    damage: float
    remaining_health: float
    opponent_health: float


# 네 경기의 결과와 기존 신경망 교체 여부를 기록한다.
@dataclass(frozen=True)
class RoundResult:
    generation: int
    trials: tuple[TrialResult, ...]
    incumbent_damage: float
    candidate_damage: float
    promoted: bool


# 같은 위치와 상대를 사용하고 학습 개체의 왼쪽·오른쪽만 교대한다.
def create_trial(side: str) -> Simulation:
    simulation = Simulation(("A", "B"), unit_types=(UNIT_TYPE,))
    left = MAP_WIDTH * 0.425
    right = MAP_WIDTH - left
    trainee = simulation.units[TRAINEE_ID]
    opponent = simulation.units[OPPONENT_ID]
    trainee.x, opponent.x = (left, right) if side == "left" else (right, left)
    trainee.y = opponent.y = MAP_HEIGHT / 2
    return simulation


# 일반 보병의 기존 신경망과 변이 후보를 비교하고 우수한 후보만 채택한다.
class InfantryTrainer:
    # 초기 신경망과 재현 가능한 변이 난수 생성기를 준비한다.
    def __init__(self, *, seed: int = 0) -> None:
        self.incumbent = NeuralNetwork(seed=seed)
        self.rng = np.random.default_rng(seed)
        self.candidate: NeuralNetwork | None = None
        self.simulation: Simulation | None = None
        self.trials: list[TrialResult] = []
        self.last_result: RoundResult | None = None
        self.completed_generations = 0

    # 기존 신경망의 복사본을 변이시키고 네 경기 비교를 시작한다.
    def start(self) -> None:
        if self.simulation is not None:
            return
        self.candidate = self.incumbent.mutated_copy(self.rng, MUTATION_RATE, MUTATION_STRENGTH)
        self.trials = []
        self.simulation = create_trial(TRIAL_PLAN[0][1])

    # 진행 중인 비교를 중단하고 마지막으로 확정된 신경망과 결과를 유지한다.
    def cancel(self) -> None:
        self.simulation = None
        self.candidate = None
        self.trials = []

    # 현재 경기를 한 틱 진행하고, 네 평가가 끝나면 후보를 선택한다.
    def step(self) -> None:
        simulation = self.simulation
        candidate = self.candidate
        if simulation is None or candidate is None:
            return

        model, side = TRIAL_PLAN[len(self.trials)]
        network = self.incumbent if model == "incumbent" else candidate
        observation = simulation.observe(TRAINEE_ID)
        simulation.step({
            TRAINEE_ID: network.predict(observation.as_inputs()),
            OPPONENT_ID: FIXED_OPPONENT_ACTION,
        })
        if not simulation.finished and simulation.tick_count < TRIAL_TICK_LIMIT:
            return

        trainee = simulation.combat_stats(TRAINEE_ID)
        opponent = simulation.combat_stats(OPPONENT_ID)
        self.trials.append(TrialResult(
            model=model,
            side=side,
            damage=trainee.effective_damage,
            remaining_health=trainee.remaining_health_ratio,
            opponent_health=opponent.remaining_health_ratio,
        ))
        if len(self.trials) < len(TRIAL_PLAN):
            self.simulation = create_trial(TRIAL_PLAN[len(self.trials)][1])
            return

        incumbent_damage = fmean(trial.damage for trial in self.trials if trial.model == "incumbent")
        candidate_damage = fmean(trial.damage for trial in self.trials if trial.model == "candidate")
        promoted = candidate_damage > incumbent_damage
        if promoted:
            self.incumbent = candidate
        self.completed_generations += 1
        self.last_result = RoundResult(
            generation=self.completed_generations, trials=tuple(self.trials),
            incumbent_damage=incumbent_damage, candidate_damage=candidate_damage,
            promoted=promoted,
        )
        self.cancel()
