import argparse
import time
from statistics import fmean
from unicodedata import east_asian_width

from match_series import MatchResult, MatchSeries
from settings.language_config import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES
from settings.simulation_config import FIXED_DT, SIMULATION_TPS
from simulation import (
    BATTLE_TICK_LIMIT,
    PREVIEW_TEAMS,
    Contact,
    MatchEndReason,
)


APP_NAME = "NeuroWar"
APP_VERSION = "0.1.0"
PROGRESS_INTERVAL_TICKS = 5 * SIMULATION_TPS

MESSAGES = {
    "en": {
        "start": "Match {number}/{matches} started ({tps} TPS). Left: {left} | Right: {right}",
        "average": "Mean per match ({count} matches): damage / survival (s) / HP remaining / attacks",
        "progress": "Running: {seconds:.0f} s | {attacks} attacks",
        "detect_progress": "Scanning: {seconds:.0f} s",
        "detection": "[{team}] {name} | Ally: {ally} | Enemy: {enemy}",
        "entry": "{name} at {distance:.1f} (dx {dx:+.1f}, dy {dy:+.1f})",
        "none": "none",
        "result": "Simulation complete: {ticks} ticks ({seconds:.2f} s).",
        "end_reason": "End reason: {reason}",
        "comparison": "Effective damage / Survival (s) / HP remaining / Attacks / Final (x, y)",
        "unit_type": "Unit type",
        "role_comparison": "Role metrics (matching unit types)",
        "role_sample": "Mean over matches with data; n/N = matches used / matches played.",
        "team": "Team {team}",
    },
    "ko": {
        "start": "{number}/{matches}경기 시작 ({tps} TPS). 왼쪽: {left}팀 | 오른쪽: {right}팀",
        "average": "경기당 평균 ({count}경기) · 유효 피해 / 생존(초) / 남은 체력 / 공격 횟수",
        "progress": "실행 중: {seconds:.0f}초 | 공격 {attacks}회",
        "detect_progress": "감지 실행 중: {seconds:.0f}초",
        "detection": "[{team}] {name} | 아군: {ally} | 적군: {enemy}",
        "entry": "{name} 거리 {distance:.1f} (ΔX {dx:+.1f}, ΔY {dy:+.1f})",
        "none": "없음",
        "result": "시뮬레이션 완료: {ticks}틱 ({seconds:.2f}초).",
        "end_reason": "종료 사유: {reason}",
        "comparison": "유효 피해 / 생존(초) / 남은 체력 / 공격 횟수 / 최종 (x, y)",
        "unit_type": "병종",
        "role_comparison": "병종별 지표 (같은 병종끼리 비교)",
        "role_sample": "값이 있는 경기의 평균 · n/N = 집계 경기 수 / 전체 경기 수",
        "team": "{team}팀",
    },
}
END_REASON_LABELS = {
    MatchEndReason.TEAM_ELIMINATED: {"en": "One team eliminated", "ko": "한 팀 전멸"},
    MatchEndReason.MUTUAL_ELIMINATION: {"en": "Both teams eliminated", "ko": "양 팀 전멸"},
    MatchEndReason.TIME_LIMIT: {"en": "Battle time limit", "ko": "경기 시간 제한"},
    MatchEndReason.TICK_LIMIT: {"en": "Requested tick limit", "ko": "지정한 틱 수 도달"},
}
UNIT_LABELS = {
    "infantry": {"en": "Infantry", "ko": "일반 보병"},
    "sniper": {"en": "Sniper", "ko": "저격병"},
    "heavy_infantry": {"en": "Heavy infantry", "ko": "중장갑병"},
    "mortar": {"en": "Mortar crew", "ko": "박격포병"},
}


ROLE_METRICS = {
    "infantry": (
        ("damage_per_survival_second", "Effective damage per second alive", "생존 1초당 유효 피해", ".2f"),
    ),
    "sniper": (
        ("first_attack_seconds", "Time to first attack (s)", "첫 공격까지(초)", ".2f"),
        ("mean_attack_distance", "Mean attack distance", "평균 공격 거리", ".1f"),
    ),
    "heavy_infantry": (
        ("damage_taken", "Damage taken", "받은 피해", ".2f"),
        ("survival_after_first_damage", "Survival after first hit (s)", "첫 피격 후 생존(초)", ".2f"),
    ),
    "mortar": (
        ("damage_per_attack", "Effective damage per attack", "공격당 유효 피해", ".2f"),
        ("mean_range_utilization", "Mean share of maximum range", "평균 사거리 활용률", ".1%"),
    ),
}


# 감지 대상과 상대 위치를 터미널에 표시할 문자열로 바꾼다.
def format_contact(contact: Contact | None, language: str) -> str:
    messages = MESSAGES[language]
    if contact is None:
        return messages["none"]
    return messages["entry"].format(
        name=UNIT_LABELS[contact.unit_type][language],
        distance=contact.distance, dx=contact.dx, dy=contact.dy,
    )


# 한글과 영문의 글자 폭을 반영해 터미널 열을 정렬한다.
def pad_terminal_column(text: str, column_width: int) -> str:
    width = sum(2 if east_asian_width(char) in {"F", "W"} else 1 for char in text)
    return text + " " * max(0, column_width - width)


# 같은 병종의 A·B팀 지표를 한 줄에 놓고, 여러 경기는 경기당 평균을 표시한다.
def print_comparison(series: MatchSeries, language: str) -> None:
    messages = MESSAGES[language]
    simulation = series.simulation
    average = len(series.results) > 1
    unit_ids = {
        (unit.unit_type, unit.team): unit_id for unit_id, unit in simulation.units.items()
    }
    print(messages["average"].format(count=len(series.results)) if average else messages["comparison"])
    team_headers = [
        messages["team"].format(team=team) for team in PREVIEW_TEAMS
    ]
    first_header = pad_terminal_column(team_headers[0], 33 if average else 48)
    print(f"{pad_terminal_column(messages['unit_type'], 16)} | {first_header} | {team_headers[1]}")
    for unit_type, labels in UNIT_LABELS.items():
        columns = []
        for team in PREVIEW_TEAMS:
            unit_id = unit_ids[unit_type, team]
            unit = simulation.units[unit_id]
            if average:
                stats = [result.stats[unit_id] for result in series.results]
                columns.append(
                    f"{fmean(item.effective_damage for item in stats):6.2f}"
                    f" / {fmean(item.survival_seconds for item in stats):6.2f}"
                    f" / {fmean(item.remaining_health_ratio for item in stats):6.1%}"
                    f" / {fmean(item.attacks for item in stats):6.2f}"
                )
            else:
                stats = series.results[0].stats[unit_id]
                columns.append(
                    f"{stats.effective_damage:6.2f} / {stats.survival_seconds:6.2f}"
                    f" / {stats.remaining_health_ratio:6.1%} / {stats.attacks:3d}"
                    f" / ({unit.x:6.1f}, {unit.y:5.1f})"
                )
        print(f"{pad_terminal_column(labels[language], 16)} | {' | '.join(columns)}")


# 병종별 지표를 계산 가능한 경기만 평균 내어 A·B팀별로 표시한다.
def print_role_comparison(series: MatchSeries, language: str) -> None:
    messages = MESSAGES[language]
    unit_ids = {
        (unit.unit_type, unit.team): unit_id
        for unit_id, unit in series.simulation.units.items()
    }
    total = len(series.results)
    print(f"\n{messages['role_comparison']}")
    print(messages["role_sample"])
    label_index = 1 if language == "en" else 2
    for unit_type, metrics in ROLE_METRICS.items():
        print(UNIT_LABELS[unit_type][language])
        for metric in metrics:
            field, _, _, spec = metric
            columns = []
            for team in PREVIEW_TEAMS:
                unit_id = unit_ids[unit_type, team]
                values = [getattr(result.stats[unit_id], field) for result in series.results]
                samples = [value for value in values if value is not None]
                value = format(fmean(samples), spec) if samples else messages["none"]
                team_label = messages["team"].format(team=team)
                columns.append(f"{team_label} {value} ({len(samples)}/{total})")
            label = pad_terminal_column(metric[label_index], 34)
            print(f"  {label} | {' | '.join(columns)}")


# 현재 경기 번호와 양 팀의 시작 진영을 터미널에 알린다.
def print_match_start(series: MatchSeries, language: str) -> None:
    left, right = reversed(PREVIEW_TEAMS) if series.sides_swapped else PREVIEW_TEAMS
    print(MESSAGES[language]["start"].format(
        number=series.match_number, matches=series.matches,
        tps=SIMULATION_TPS, left=left, right=right,
    ), flush=True)


# 경기 종료 사유를 알리고, 마지막 경기에서는 비교 결과를 출력한다.
def print_match_result(series: MatchSeries, result: MatchResult, language: str) -> None:
    messages = MESSAGES[language]
    simulation = series.simulation
    print(messages["result"].format(
        ticks=result.ticks, seconds=simulation.elapsed_seconds,
    ))
    if not series.detect:
        print(messages["end_reason"].format(reason=END_REASON_LABELS[result.reason][language]), flush=True)
        if result.number == series.matches:
            print_comparison(series, language)
            print_role_comparison(series, language)
        return

    for unit_id, unit in simulation.units.items():
        observation = simulation.observe(unit_id)
        print(messages["detection"].format(
            team=unit.team, name=UNIT_LABELS[unit.unit_type][language],
            ally=format_contact(observation.ally, language),
            enemy=format_contact(observation.enemy, language),
        ))


# 화면 없이 각 경기를 60 TPS로 실행하고 중간 진행 상태를 표시한다.
def run_headless(
    tick_limit: int, language: str = DEFAULT_LANGUAGE, *,
    detect: bool = False, brain: bool = False, matches: int = 1,
) -> None:
    messages = MESSAGES[language]
    series = MatchSeries(matches, tick_limit, brain=brain, detect=detect)
    while True:
        print_match_start(series, language)
        simulation = series.simulation
        started_at = time.monotonic()
        while True:
            deadline = started_at + (simulation.tick_count + 1) * FIXED_DT
            remaining = deadline - time.monotonic()
            if remaining > 0:
                time.sleep(remaining)
            result = series.step()
            if result is not None:
                break
            if simulation.tick_count % PROGRESS_INTERVAL_TICKS == 0:
                progress_key = "detect_progress" if detect else "progress"
                print(messages[progress_key].format(
                    seconds=simulation.elapsed_seconds,
                    attacks=sum(unit.attacks for unit in simulation.units.values()),
                ), flush=True)
        print_match_result(series, result, language)
        if not series.next_match():
            return



# 명령줄 옵션을 읽고 Headless 모드를 시작한다.
def main() -> None:
    parser = argparse.ArgumentParser(
        prog=APP_NAME,
        description="Run the headless combat, detection, or neural network preview.",
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {APP_VERSION}")
    parser.add_argument(
        "--ticks", type=int, default=BATTLE_TICK_LIMIT,
        help=f"stop after this many ticks (1 to {BATTLE_TICK_LIMIT})",
    )
    parser.add_argument(
        "--language", choices=SUPPORTED_LANGUAGES,
        help="override the saved window language or the default Headless language",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--detect", action="store_true", help="show detection results without combat")
    mode.add_argument("--brain", action="store_true", help="control units with the untrained neural network")
    parser.add_argument("--matches", type=int, default=1, help="number of consecutive matches")
    parser.add_argument("--view", action="store_true", help="open the keyboard-controlled window")
    args = parser.parse_args()
    if not 1 <= args.ticks <= BATTLE_TICK_LIMIT:
        parser.error(f"--ticks must be between 1 and {BATTLE_TICK_LIMIT}")

    if args.matches < 1:
        parser.error("--matches must be at least 1")
    if args.detect and args.matches != 1:
        parser.error("--detect supports one match")

    if args.view:
        from ui.app import run_window

        run_window(
            APP_NAME, args.language,
            lambda: MatchSeries(args.matches, args.ticks, brain=args.brain, detect=args.detect),
            print_match_start,
            print_match_result,
        )
    else:
        run_headless(
            args.ticks, args.language or DEFAULT_LANGUAGE,
            detect=args.detect, brain=args.brain, matches=args.matches,
        )


if __name__ == "__main__":
    main()
