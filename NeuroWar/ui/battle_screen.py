from collections.abc import Callable

import pygame

from match_series import MatchResult, MatchSeries, save_snapshot
from settings.display_config import BACKGROUND_COLOR, BLUE_TEAM_COLOR, RED_TEAM_COLOR, SHOW_VISION
from settings.simulation_config import DEFAULT_SPEED, MAP_HEIGHT, MAP_WIDTH, SIMULATION_SPEEDS, SIMULATION_TPS
from simulation import DETECTION_RADIUS, PREVIEW_TEAMS
from units.unit_types import UNIT_TYPES


TEAM_COLORS = dict(zip(PREVIEW_TEAMS, (BLUE_TEAM_COLOR, RED_TEAM_COLOR), strict=True))
TEXT_COLOR = (234, 241, 247)
ROLE_NUMBERS = {unit_type: number for number, unit_type in enumerate(UNIT_TYPES, start=1)}


# 현재 경기의 배속, 일시 정지, 시야 및 저장 조작을 담당한다.
class BattleScreen:
    # 메뉴에서 시작한 새 경기의 상태와 터미널 출력 함수를 연결한다.
    def __init__(
        self, series: MatchSeries, labels: dict[str, str],
        on_start: Callable[[MatchSeries], None],
        on_result: Callable[[MatchSeries, MatchResult], None],
    ) -> None:
        self.series = series
        self.labels = labels
        self.on_start = on_start
        self.on_result = on_result
        self.speed_index = SIMULATION_SPEEDS.index(DEFAULT_SPEED)
        self.paused = False
        self.show_vision = SHOW_VISION
        self.pending_ticks = 0.0
        self.notice = ""
        self.on_start(self.series)

    # 경기 중의 배속, 일시 정지, 시야와 저장 키를 처리한다.
    def handle_key(self, key: int) -> None:
        if key == pygame.K_UP:
            self.speed_index = min(self.speed_index + 1, len(SIMULATION_SPEEDS) - 1)
        elif key == pygame.K_DOWN:
            self.speed_index = max(self.speed_index - 1, 0)
        elif key == pygame.K_SPACE:
            self.paused = not self.paused
        elif key == pygame.K_v:
            self.show_vision = not self.show_vision
        elif key == pygame.K_s:
            try:
                path = save_snapshot(self.series)
            except OSError as error:
                self.notice = self.labels["save_error"].format(error=error.strerror or error)
            else:
                self.notice = self.labels["saved"].format(file=path.name)
            print(self.notice, flush=True)

    # 화면 프레임의 경과 시간을 배속에 맞춰 60 TPS의 고정 틱으로 변환한다.
    def advance(self, frame_seconds: float) -> None:
        series = self.series
        if self.paused or len(series.results) == series.matches:
            return
        self.pending_ticks += frame_seconds * SIMULATION_TPS * SIMULATION_SPEEDS[self.speed_index]
        while self.pending_ticks >= 1:
            self.pending_ticks -= 1
            result = series.step()
            if result is not None:
                self.on_result(series, result)
                self.pending_ticks = 0.0
                if series.next_match():
                    self.on_start(series)
                break


# 경기 화면의 좌표, 상태, 시야 범위를 표시한다.
def draw_battle(
    window: pygame.Surface, session: BattleScreen, small_font: pygame.font.Font,
) -> None:
    bounds = window.get_rect()
    window.fill(BACKGROUND_COLOR)
    series = session.series
    simulation = series.simulation
    state = "paused" if session.paused else "running"
    if len(series.results) == series.matches:
        state = "complete"
    status = session.labels["status"].format(
        match=series.match_number, total=series.matches, seconds=simulation.elapsed_seconds,
        speed=SIMULATION_SPEEDS[session.speed_index], state=session.labels[state],
    )
    window.blit(small_font.render(status, True, TEXT_COLOR), (16, 10))
    window.blit(small_font.render(session.labels["roles"], True, TEXT_COLOR), (16, 34))
    window.blit(small_font.render(session.labels["controls"], True, TEXT_COLOR), (16, bounds.bottom - 30))
    if session.notice:
        window.blit(small_font.render(session.notice, True, TEXT_COLOR), (16, bounds.bottom - 54))

    available = pygame.Rect(16, 62, max(1, bounds.width - 32), max(1, bounds.height - 126))
    arena = pygame.Rect(0, 0, MAP_WIDTH, MAP_HEIGHT).fit(available)
    if arena.width == 0 or arena.height == 0:
        return
    pygame.draw.rect(window, (25, 42, 50), arena)
    pygame.draw.rect(window, (71, 95, 105), arena, 1)
    window.set_clip(arena)
    positions = {
        unit_id: (
            arena.left + round(unit.x / MAP_WIDTH * (arena.width - 1)),
            arena.top + round(unit.y / MAP_HEIGHT * (arena.height - 1)),
        )
        for unit_id, unit in simulation.units.items() if unit.health > 0
    }
    if session.show_vision:
        radius = max(1, round(DETECTION_RADIUS * arena.width / MAP_WIDTH))
        for unit_id, position in positions.items():
            color = TEAM_COLORS[simulation.units[unit_id].team]
            pygame.draw.circle(window, tuple(channel // 2 for channel in color), position, radius, 1)

    for unit_id, position in positions.items():
        unit = simulation.units[unit_id]
        pygame.draw.circle(window, TEAM_COLORS[unit.team], position, 12)
        image = small_font.render(str(ROLE_NUMBERS[unit.unit_type]), True, (16, 25, 32))
        window.blit(image, image.get_rect(center=position))
    window.set_clip(None)
