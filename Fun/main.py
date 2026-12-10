import sys
import ctypes

# Windows DPI 인식 설정
if sys.platform == "win32":
    ctypes.windll.shcore.SetProcessDpiAwareness(2)

import pygame
import config
import vision
import menu

from simulation import Simulation
from app_settings import AppSettings


# ==============================
# 프로그램 환경 설정 적용
# ==============================

def apply_app_settings(settings):

    config.SHOW_VISION = settings.get(
        "show_vision"
    )

    config.SHOW_SCORE = settings.get(
        "show_score"
    )

    config.SHOW_ENERGY = settings.get(
        "show_energy"
    )

    config.SHOW_TRAIL = settings.get(
        "show_trail"
    )

    config.SHOW_STATISTICS = settings.get(
        "show_statistics"
    )


# ==============================
# 시뮬레이션 화면 생성
# ==============================

def create_screen(settings):

    window_width = settings.get(
        "window_width"
    )

    window_height = settings.get(
        "window_height"
    )

    fullscreen = settings.get(
        "fullscreen"
    )

    if fullscreen:

        screen = pygame.display.set_mode(
            (window_width, window_height),
            pygame.FULLSCREEN
        )

    else:

        screen = pygame.display.set_mode(
            (window_width, window_height)
        )

    return screen


# ==============================
# 실제 시뮬레이션 맵 화면 생성
# ==============================

def create_map_surface():

    return pygame.Surface(
        (
            config.MAP_WIDTH,
            config.MAP_HEIGHT
        )
    ).convert()


# ==============================
# 화면 확대 및 중앙 배치
# ==============================

def render_map(screen, map_surface):

    screen_width, screen_height = (
        screen.get_size()
    )

    map_width, map_height = (
        map_surface.get_size()
    )

    # 맵의 가로세로 비율 유지
    scale = min(
        screen_width / map_width,
        screen_height / map_height
    )

    scaled_width = max(
        1,
        int(map_width * scale)
    )

    scaled_height = max(
        1,
        int(map_height * scale)
    )

    # 화면 중앙 좌표 계산
    offset_x = (
        screen_width - scaled_width
    ) // 2

    offset_y = (
        screen_height - scaled_height
    ) // 2

    # 남는 화면 영역 채우기
    screen.fill((10, 14, 18))

    # 맵 크기가 동일하면 확대 연산 생략
    if (
        scaled_width == map_width
        and scaled_height == map_height
    ):

        scaled_surface = map_surface

    else:

        scaled_surface = pygame.transform.smoothscale(
            map_surface,
            (scaled_width, scaled_height)
        )

    screen.blit(
        scaled_surface,
        (offset_x, offset_y)
    )


# ==============================
# 시뮬레이션 통계 표시
# ==============================

def draw_statistics(
    screen,
    simulation,
    font,
    clock,
    speed,
    paused,
    ui_scale
):

    if not config.SHOW_STATISTICS:

        return

    current_best = max(
        (
            creature.score
            for creature in simulation.creatures
        ),
        default=0
    )

    # 세대 제한시간 표시
    if config.GENERATION_TIME is None:

        generation_limit = "Unlimited"

    else:

        generation_limit = f"{config.GENERATION_TIME}s"

    status_lines = [

        f"Simulation: {simulation.save_name}",

        f"Generation: "
        f"{simulation.evolution.generation}",

        f"Population: "
        f"{len(simulation.creatures)} / "
        f"{config.CREATURE_COUNT}",

        f"Food: {len(simulation.foods)}",

        f"Time: "
        f"{simulation.generation_timer:.1f} / "
        f"{config.GENERATION_TIME}s",

        f"Current Best: {current_best:.1f}",

        f"Last Best: "
        f"{simulation.evolution.last_best_score:.1f}",

        f"Record: "
        f"{simulation.evolution.best_score:.1f}",

        f"Speed: x{speed}",

        f"FPS: {clock.get_fps():.1f}",

        f"Simulation TPS: {config.SIMULATION_TPS}",

        f"Status: "
        f"{'Paused' if paused else 'Running'}"

    ]

    margin = max(
        1,
        int(10 * ui_scale)
    )

    line_height = max(
        1,
        int(24 * ui_scale)
    )

    for i, line in enumerate(status_lines):

        text = font.render(
            line,
            True,
            config.WHITE
        )

        screen.blit(
            text,
            (
                margin,
                margin + i * line_height
            )
        )


# ==============================
# 시뮬레이션 실행
# ==============================

def run_simulation(simulation, settings):

    # 프로그램 환경 설정 적용
    apply_app_settings(settings)

    pygame.init()

    try:

        # 실제 프로그램 화면
        screen = create_screen(settings)

        # 내부 시뮬레이션 맵
        map_surface = create_map_surface()

        pygame.display.set_caption(
            f"NeuroTest - {simulation.save_name}"
        )

        clock = pygame.time.Clock()

        # ==============================
        # 화면 환경 설정
        # ==============================

        render_fps = settings.get(
            "render_fps"
        )

        ui_scale = settings.get(
            "ui_scale"
        )

        default_speed = settings.get(
            "default_speed"
        )

        font = pygame.font.SysFont(
            None,
            max(12, int(26 * ui_scale))
        )

        score_font = pygame.font.SysFont(
            None,
            max(8, int(18 * ui_scale))
        )

        # ==============================
        # 기본 실행 배속 설정
        # ==============================

        if default_speed in config.SIMULATION_SPEEDS:

            speed_index = (
                config.SIMULATION_SPEEDS.index(
                    default_speed
                )
            )

        else:

            speed_index = (
                config.DEFAULT_SPEED_INDEX
            )

        # ==============================
        # 시뮬레이션 연산 설정
        # ==============================

        fixed_dt = config.FIXED_DT

        accumulator = 0.0

        # 프레임당 최대 연산 횟수
        max_steps_per_frame = 300

        running = True

        paused = False

        # ==============================
        # 메인 시뮬레이션 반복문
        # ==============================

        while running:

            # 실제 경과 시간 측정
            frame_dt = (
                clock.tick(render_fps) / 1000.0
            )

            # 일시적인 멈춤으로 인한
            # 과도한 연산 누적 방지
            frame_dt = min(
                frame_dt,
                0.25
            )

            # ==============================
            # 이벤트 처리
            # ==============================

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    running = False

                if event.type == pygame.KEYDOWN:

                    # 시야 표시 전환
                    if event.key == pygame.K_v:

                        config.SHOW_VISION = (
                            not config.SHOW_VISION
                        )

                    # 배속 증가
                    elif event.key == pygame.K_UP:

                        speed_index = min(
                            speed_index + 1,
                            len(
                                config.SIMULATION_SPEEDS
                            ) - 1
                        )

                    # 배속 감소
                    elif event.key == pygame.K_DOWN:

                        speed_index = max(
                            speed_index - 1,
                            0
                        )

                    # 일시정지 및 재개
                    elif event.key == pygame.K_SPACE:

                        paused = not paused

                        accumulator = 0.0

                        frame_dt = 0.0

                    # 수동 저장
                    elif event.key == pygame.K_s:

                        try:

                            simulation.save()

                        except OSError as error:

                            print(
                                f"[SAVE ERROR] {error}"
                            )

                    # 메인 메뉴 복귀
                    elif event.key == pygame.K_ESCAPE:

                        running = False

            if not running:

                break

            # ==============================
            # 현재 실행 배속
            # ==============================

            speed = config.SIMULATION_SPEEDS[
                speed_index
            ]

            # ==============================
            # 시뮬레이션 연산
            # FPS와 TPS 분리
            # ==============================

            if not paused:

                accumulator += (
                    frame_dt * speed
                )

                steps = 0

                while (
                    accumulator >= fixed_dt
                    and steps < max_steps_per_frame
                ):

                    simulation.update(
                        fixed_dt
                    )

                    accumulator -= fixed_dt

                    steps += 1

                # 연산 성능 부족 시
                # 무한 누적 방지
                if (
                    steps >= max_steps_per_frame
                    and accumulator >= fixed_dt
                ):

                    accumulator %= fixed_dt

            # ==============================
            # 시야 정보 갱신
            # ==============================

            if config.SHOW_VISION:

                for creature in simulation.creatures:

                    vision.sense(
                        creature,
                        simulation.foods
                    )

            # ==============================
            # 내부 맵 그리기
            # ==============================

            map_surface.fill(
                config.BACKGROUND_COLOR
            )

            # 먹이 표시
            for food in simulation.foods:

                food.draw(
                    map_surface
                )

            # 개체 표시
            for creature in simulation.creatures:

                creature.draw(
                    map_surface,
                    score_font
                )

            # ==============================
            # 실제 화면에 맵 출력
            # ==============================

            render_map(
                screen,
                map_surface
            )

            # ==============================
            # 시뮬레이션 통계 출력
            # ==============================

            draw_statistics(
                screen,
                simulation,
                font,
                clock,
                speed,
                paused,
                ui_scale
            )

            # 화면 갱신
            pygame.display.flip()

    finally:

        # ==============================
        # 종료 시 데이터 저장
        # ==============================

        try:

            simulation.save()

        except OSError as error:

            print(
                f"[SAVE ERROR] {error}"
            )

        finally:

            pygame.quit()


# ==============================
# 프로그램 메인
# ==============================

def main():

    while True:

        # GUI 메인 메뉴 실행
        selection = menu.start_menu()

        # 프로그램 종료
        if selection is None:

            return

        save_name, load = selection

        try:

            # 최신 프로그램 환경 설정 불러오기
            settings = AppSettings()

            # 시뮬레이션 생성 또는 불러오기
            simulation = Simulation(
                save_name,
                load=load
            )

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError
        ) as error:

            print(
                f"[ERROR] {error}"
            )

            continue

        # 시뮬레이션 실행
        run_simulation(
            simulation,
            settings
        )

        # 종료 후 GUI 메인 메뉴 복귀


# ==============================
# 프로그램 시작
# ==============================

if __name__ == "__main__":

    main()