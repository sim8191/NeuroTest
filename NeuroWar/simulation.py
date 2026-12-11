from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from enum import Enum
from math import hypot, isfinite
from typing import TYPE_CHECKING

from settings.simulation_config import (
    BATTLE_TIME_LIMIT,
    FIXED_DT,
    MAP_HEIGHT,
    MAP_WIDTH,
    SIMULATION_TPS,
)
from units.unit_types import UNIT_TYPES

if TYPE_CHECKING:
    from brains.neural_network import NeuralDecision


BATTLE_TICK_LIMIT = BATTLE_TIME_LIMIT * SIMULATION_TPS
PREVIEW_TEAMS = ("A", "B")

# Temporary conversions for the headless preview.
MAP_UNITS_PER_SECOND_PER_SPEED_POINT = 20.0
HEALTH_PER_POINT = 5
RANGE_PER_POINT = 60.0
# 모든 병종이 공유하는 현재 공격 간격 (60 TPS에서 1초).
ATTACK_INTERVAL_TICKS = SIMULATION_TPS
# 신경망 입력을 검증하기 위한 임시 감지 반경.
DETECTION_RADIUS = 300.0


# 경기에서 발생한 종료 사유와 실행 옵션으로 인한 중단을 구분한다.
class MatchEndReason(Enum):
    TEAM_ELIMINATED = "team_eliminated"
    MUTUAL_ELIMINATION = "mutual_elimination"
    TIME_LIMIT = "time_limit"
    TICK_LIMIT = "tick_limit"


# 같은 병종끼리 비교할 때 쓰는 공통 지표와 역할별 지표를 담는다.
@dataclass(frozen=True)
class UnitCombatStats:
    effective_damage: float
    survival_seconds: float
    remaining_health_ratio: float
    attacks: int
    damage_per_survival_second: float | None
    first_attack_seconds: float | None
    mean_attack_distance: float | None
    damage_taken: int
    survival_after_first_damage: float | None
    damage_per_attack: float | None
    mean_range_utilization: float | None


# 한 감지 대상의 ID와 관측자 기준 상대 위치를 담는다.
@dataclass(frozen=True)
class Contact:
    unit_id: str
    unit_type: str
    dx: float
    dy: float
    distance: float


# 가장 가까운 아군과 적군을 각각 한 개체씩 기록한다.
@dataclass(frozen=True)
class UnitObservation:
    ally: Contact | None = None
    enemy: Contact | None = None

    # 아군과 적군 순서로 [존재 여부, 상대 X, 상대 Y, 거리]를 반환한다.
    def as_inputs(self) -> tuple[float, ...]:
        values = []
        for contact in (self.ally, self.enemy):
            if contact is None:
                values.extend((0.0, 0.0, 0.0, 0.0))
            else:
                values.extend((
                    1.0,
                    contact.dx / DETECTION_RADIUS,
                    contact.dy / DETECTION_RADIUS,
                    contact.distance / DETECTION_RADIUS,
                ))
        return tuple(values)


# 한 개체의 위치, 체력, 이동 목표와 공격 상태를 가진다.
@dataclass
class UnitState:
    unit_type: str
    x: float
    y: float
    move_speed: float
    health: int
    team: str | None = None
    destination: tuple[float, float] | None = None
    next_attack_tick: int = 0
    attacks: int = 0
    effective_damage: float = 0.0
    eliminated_tick: int | None = None
    first_attack_tick: int | None = None
    first_damage_tick: int | None = None
    attack_distance_total: float = 0.0

    # 고정된 한 틱 동안 목적지를 향해 이동한다.
    def advance(self) -> None:
        if self.destination is None:
            return

        target_x, target_y = self.destination
        dx = target_x - self.x
        dy = target_y - self.y
        distance = hypot(dx, dy)
        step_distance = self.move_speed * FIXED_DT

        if distance <= step_distance:
            self.x, self.y = self.destination
            self.destination = None
            return

        fraction = step_distance / distance
        self.x += dx * fraction
        self.y += dy * fraction

    # 신경망의 이동 방향을 한 틱의 이동 거리로 바꾸고 맵 경계를 적용한다.
    def advance_in_direction(self, move_x: float, move_y: float) -> None:
        step_distance = self.move_speed * FIXED_DT
        self.x = min(max(self.x + move_x * step_distance, 0.0), MAP_WIDTH)
        self.y = min(max(self.y + move_y * step_distance, 0.0), MAP_HEIGHT)


# 화면 출력 없이 배치, 이동, 감지, 공격을 처리한다.
class Simulation:
    # 초기 병종을 맵에 놓고, 지정된 팀과 모드를 적용한다.
    def __init__(
        self, teams: tuple[str, ...] = (), *, attacks_enabled: bool = True,
        unit_types: tuple[str, ...] | None = None,
    ) -> None:
        self.tick_count = 0
        self.combat_enabled = bool(teams) and attacks_enabled
        selected_types = tuple(UNIT_TYPES) if unit_types is None else unit_types
        lane_height = MAP_HEIGHT / (len(selected_types) + 1)
        self.units: dict[str, UnitState] = {}
        for team in teams or (None,):
            for lane, unit_type in enumerate(selected_types, start=1):
                stats = UNIT_TYPES[unit_type]
                unit_id = f"{team}:{unit_type}" if team is not None else unit_type
                self.units[unit_id] = UnitState(
                    unit_type=unit_type,
                    x=MAP_WIDTH * 0.1,
                    y=lane * lane_height,
                    move_speed=stats["move_speed"] * MAP_UNITS_PER_SECOND_PER_SPEED_POINT,
                    health=stats["health"] * HEALTH_PER_POINT,
                    team=team,
                )

    # 진행한 틱을 시뮬레이션 시간(초)으로 환산한다.
    @property
    def elapsed_seconds(self) -> float:
        return self.tick_count * FIXED_DT

    # 전멸 여부를 먼저 확인하고, 이어서 경기 시간 제한을 확인한다.
    @property
    def end_reason(self) -> MatchEndReason | None:
        if self.combat_enabled:
            surviving_teams = {unit.team for unit in self.units.values() if unit.health > 0}
            if not surviving_teams:
                return MatchEndReason.MUTUAL_ELIMINATION
            if len(surviving_teams) == 1:
                return MatchEndReason.TEAM_ELIMINATED
        if self.tick_count >= BATTLE_TICK_LIMIT:
            return MatchEndReason.TIME_LIMIT
        return None

    # 경기 종료 사유가 생겼는지 확인한다.
    @property
    def finished(self) -> bool:
        return self.end_reason is not None

    # 개체의 생존 시간과 공격·피격 기록에서 비교 지표를 계산한다.
    def combat_stats(self, unit_id: str) -> UnitCombatStats:
        unit = self.units[unit_id]
        stats = UNIT_TYPES[unit.unit_type]
        max_health = stats["health"] * HEALTH_PER_POINT
        attack_range = stats["attack_range"] * RANGE_PER_POINT
        survival_ticks = self.tick_count if unit.eliminated_tick is None else unit.eliminated_tick
        survival_seconds = survival_ticks * FIXED_DT
        mean_distance = unit.attack_distance_total / unit.attacks if unit.attacks else None

        return UnitCombatStats(
            effective_damage=unit.effective_damage,
            survival_seconds=survival_seconds,
            remaining_health_ratio=unit.health / max_health,
            attacks=unit.attacks,
            damage_per_survival_second=unit.effective_damage / survival_seconds if survival_seconds else None,
            first_attack_seconds=unit.first_attack_tick * FIXED_DT if unit.first_attack_tick is not None else None,
            mean_attack_distance=mean_distance,
            damage_taken=max_health - unit.health,
            survival_after_first_damage=(
                (survival_ticks - unit.first_damage_tick) * FIXED_DT
                if unit.first_damage_tick is not None else None
            ),
            damage_per_attack=unit.effective_damage / unit.attacks if unit.attacks else None,
            mean_range_utilization=mean_distance / attack_range if mean_distance is not None else None,
        )

    # 맵 경계를 적용한 목적지를 개체에 지정한다.
    def order_move(self, unit_id: str, x: float, y: float) -> None:
        if not isfinite(x) or not isfinite(y):
            raise ValueError("Destination coordinates must be finite.")
        self.units[unit_id].destination = (
            min(max(x, 0.0), MAP_WIDTH),
            min(max(y, 0.0), MAP_HEIGHT),
        )

    # 범위 안에서 가장 가까운 아군과 적군을 찾아 상대 좌표로 돌려준다.
    def observe(self, unit_id: str) -> UnitObservation:
        observer = self.units[unit_id]
        if observer.health <= 0 or observer.team is None:
            return UnitObservation()

        nearest: dict[str, Contact] = {}
        for candidate_id, candidate in self.units.items():
            if candidate_id == unit_id or candidate.health <= 0 or candidate.team is None:
                continue

            dx = candidate.x - observer.x
            dy = candidate.y - observer.y
            distance = hypot(dx, dy)
            if distance > DETECTION_RADIUS:
                continue

            group = "ally" if candidate.team == observer.team else "enemy"
            previous = nearest.get(group)
            if previous is None or distance < previous.distance:
                nearest[group] = Contact(candidate_id, candidate.unit_type, dx, dy, distance)

        return UnitObservation(ally=nearest.get("ally"), enemy=nearest.get("enemy"))

    # 지정된 행동 또는 기존 목적지로 이동한 뒤 한 틱의 공격을 처리한다.
    def step(self, actions: dict[str, NeuralDecision] | None = None) -> None:
        if self.finished:
            return

        self.tick_count += 1
        for unit_id, unit in self.units.items():
            if unit.health <= 0:
                continue
            if actions is None:
                unit.advance()
            else:
                action = actions.get(unit_id)
                if action is not None:
                    unit.advance_in_direction(action.move_x, action.move_y)

        if self.combat_enabled:
            requested_attackers = None if actions is None else {
                unit_id for unit_id, action in actions.items() if action.attack
            }
            self.resolve_attacks(requested_attackers)

    # 공격을 요청한 개체의 사거리와 간격을 확인하고 피해를 동시에 적용한다.
    def resolve_attacks(self, requested_attackers: set[str] | None = None) -> None:
        alive = {
            unit_id: unit for unit_id, unit in self.units.items() if unit.health > 0
        }
        pending_hits: dict[str, list[tuple[UnitState, int]]] = defaultdict(list)
        for attacker_id, attacker in alive.items():
            if requested_attackers is not None and attacker_id not in requested_attackers:
                continue
            if self.tick_count < attacker.next_attack_tick:
                continue

            stats = UNIT_TYPES[attacker.unit_type]
            nearest_distance = stats["attack_range"] * RANGE_PER_POINT
            target_id = None
            for candidate_id, candidate in alive.items():
                if candidate.team == attacker.team:
                    continue
                distance = hypot(candidate.x - attacker.x, candidate.y - attacker.y)
                if distance <= nearest_distance and (target_id is None or distance < nearest_distance):
                    nearest_distance = distance
                    target_id = candidate_id

            if target_id is not None:
                defense = UNIT_TYPES[alive[target_id].unit_type]["defense"]
                damage = max(1, stats["attack"] - defense)
                pending_hits[target_id].append((attacker, damage))
                attacker.next_attack_tick = self.tick_count + ATTACK_INTERVAL_TICKS
                attacker.attacks += 1
                attacker.attack_distance_total += nearest_distance
                if attacker.first_attack_tick is None:
                    attacker.first_attack_tick = self.tick_count

        # 동시에 들어온 피해는 실제 체력 감소량을 기준으로 공격자에게 비례 배분한다.
        for unit_id, hits in pending_hits.items():
            unit = alive[unit_id]
            total_damage = sum(damage for _, damage in hits)
            effective_damage = min(unit.health, total_damage)
            unit.health -= effective_damage
            if unit.first_damage_tick is None:
                unit.first_damage_tick = self.tick_count
            for attacker, damage in hits:
                attacker.effective_damage += effective_damage * damage / total_damage
            if unit.health == 0:
                unit.eliminated_tick = self.tick_count
                unit.destination = None


# 맵을 가로지르는 기본 이동 확인용 배치를 만든다.
def create_movement_preview() -> Simulation:
    simulation = Simulation()
    for unit_id, unit in simulation.units.items():
        simulation.order_move(unit_id, MAP_WIDTH * 0.9, unit.y)
    return simulation


# 두 팀에 병종을 하나씩 배치하고 같은 병종이 서로 마주 보도록 한다.
def create_combat_preview(
    *, attacks_enabled: bool = True, sides_swapped: bool = False,
) -> Simulation:
    simulation = Simulation(PREVIEW_TEAMS, attacks_enabled=attacks_enabled)
    left_x, right_x = MAP_WIDTH * 0.4, MAP_WIDTH * 0.6
    if sides_swapped:
        left_x, right_x = right_x, left_x
    for unit_id, unit in simulation.units.items():
        if unit.team == PREVIEW_TEAMS[0]:
            unit.x, target_x = left_x, right_x
        else:
            unit.x, target_x = right_x, left_x
        simulation.order_move(unit_id, target_x, unit.y)

    return simulation
