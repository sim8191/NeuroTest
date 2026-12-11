from dataclasses import asdict, dataclass
import json
from pathlib import Path
from uuid import uuid4

from settings.storage_config import SAVE_DIRECTORY, SAVE_VERSION
from simulation import MatchEndReason, UnitCombatStats, create_combat_preview


# 한 경기의 종료 사유와 각 개체의 공통 지표를 저장한다.
@dataclass(frozen=True)
class MatchResult:
    number: int
    sides_swapped: bool
    ticks: int
    reason: MatchEndReason
    stats: dict[str, UnitCombatStats]


# Headless와 화면 모드에서 같은 규칙으로 연속 경기를 진행한다.
class MatchSeries:
    # 경기 수와 틱 제한을 지정하고 첫 경기를 준비한다.
    def __init__(
        self, matches: int, tick_limit: int, *, brain: bool = False, detect: bool = False,
    ) -> None:
        self.matches = matches
        self.tick_limit = tick_limit
        self.brain = brain
        self.detect = detect
        self.match_number = 1
        self.results: list[MatchResult] = []
        self.simulation = create_combat_preview(attacks_enabled=not detect)
        self.network = None
        if brain:
            from brains.neural_network import NeuralNetwork

            self.network = NeuralNetwork(seed=0)

    # 짝수 번째 경기인지 확인해 A팀과 B팀의 시작 진영을 구분한다.
    @property
    def sides_swapped(self) -> bool:
        return self.match_number % 2 == 0

    # 현재 경기를 한 틱 진행하고, 끝난 경우에만 결과를 기록한다.
    def step(self) -> MatchResult | None:
        if len(self.results) == self.match_number:
            return None
        simulation = self.simulation
        actions = None
        if self.network is not None:
            actions = {
                unit_id: self.network.predict(simulation.observe(unit_id).as_inputs())
                for unit_id, unit in simulation.units.items()
                if unit.health > 0
            }
        simulation.step(actions)
        if simulation.tick_count < self.tick_limit and not simulation.finished:
            return None

        result = MatchResult(
            number=self.match_number,
            sides_swapped=self.sides_swapped,
            ticks=simulation.tick_count,
            reason=simulation.end_reason or MatchEndReason.TICK_LIMIT,
            stats={unit_id: simulation.combat_stats(unit_id) for unit_id in simulation.units},
        )
        self.results.append(result)
        return result

    # 완료된 경기 다음에 시작 진영을 바꿔 새 경기를 연다.
    def next_match(self) -> bool:
        if len(self.results) != self.match_number or self.match_number >= self.matches:
            return False
        self.match_number += 1
        self.simulation = create_combat_preview(
            attacks_enabled=not self.detect, sides_swapped=self.sides_swapped,
        )
        return True


# 현재 경기 상태를 프로젝트의 saves 폴더 아래에 별도 JSON 파일로 저장한다.
def save_snapshot(series: MatchSeries, directory: Path | None = None) -> Path:
    if directory is None:
        directory = Path(__file__).resolve().parent / SAVE_DIRECTORY / "manual"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"match-{series.match_number}-{uuid4().hex[:12]}.json"
    data = {
        "save_version": SAVE_VERSION,
        "match": series.match_number,
        "matches": series.matches,
        "ticks": series.simulation.tick_count,
        "tick_limit": series.tick_limit,
        "sides_swapped": series.sides_swapped,
        "mode": "brain" if series.brain else "detect" if series.detect else "combat",
        "units": {unit_id: asdict(unit) for unit_id, unit in series.simulation.units.items()},
        "results": [
            {
                "match": result.number,
                "sides_swapped": result.sides_swapped,
                "ticks": result.ticks,
                "reason": result.reason.value,
                "stats": {unit_id: asdict(stats) for unit_id, stats in result.stats.items()},
            }
            for result in series.results
        ],
    }
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    with path.open("x", encoding="utf-8") as file:
        file.write(payload)
    return path
