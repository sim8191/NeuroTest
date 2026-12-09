import pygame
import config
import vision

from simulation import Simulation


def main():

    pygame.init()

    screen = pygame.display.set_mode(
        (config.WIDTH, config.HEIGHT)
    )

    pygame.display.set_caption("NeuroTest")

    clock = pygame.time.Clock()

    font = pygame.font.SysFont(None, 26)
    score_font = pygame.font.SysFont(None, 18)

    # 시뮬레이션 생성
    simulation = Simulation()

    # 배속 설정
    speed_index = config.DEFAULT_SPEED_INDEX

    # 고정 시뮬레이션 시간 간격
    fixed_dt = 1.0 / config.FPS

    running = True
    paused = False

    while running:

        clock.tick(config.FPS)

        # ==============================
        # 이벤트 처리
        # ==============================

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                # 시야 표시 전환
                if event.key == pygame.K_v:
                    config.SHOW_VISION = not config.SHOW_VISION

                # 배속 증가
                elif event.key == pygame.K_UP:

                    speed_index = min(
                        speed_index + 1,
                        len(config.SIMULATION_SPEEDS) - 1
                    )

                # 배속 감소
                elif event.key == pygame.K_DOWN:

                    speed_index = max(
                        speed_index - 1,
                        0
                    )

                # 일시 정지
                elif event.key == pygame.K_SPACE:
                    paused = not paused

        if not running:
            break

        speed = config.SIMULATION_SPEEDS[speed_index]

        # ==============================
        # 시뮬레이션 연산
        # ==============================

        if not paused:

            for _ in range(speed):

                simulation.update(fixed_dt)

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
        # 화면 출력
        # ==============================

        screen.fill(config.BACKGROUND_COLOR)

        for food in simulation.foods:
            food.draw(screen)

        for creature in simulation.creatures:
            creature.draw(screen, score_font)

        # 현재 생존 개체 최고 점수
        current_best = max(
            (
                creature.score
                for creature in simulation.creatures
            ),
            default=0
        )

        # ==============================
        # 상태 정보 표시
        # ==============================

        status_lines = [

            f"Generation: {simulation.evolution.generation}",

            f"Population: {len(simulation.creatures)}"
            f" / {config.CREATURE_COUNT}",

            f"Food: {len(simulation.foods)}",

            f"Time: {simulation.generation_timer:.1f}"
            f" / {config.GENERATION_TIME}s",

            f"Current Best: {current_best:.1f}",

            f"Last Best: {simulation.evolution.last_best_score:.1f}",

            f"Record: {simulation.evolution.best_score:.1f}",

            f"Speed: x{speed}",

            f"FPS: {clock.get_fps():.1f}",

            f"Status: {'Paused' if paused else 'Running'}"
        ]

        for i, line in enumerate(status_lines):

            text = font.render(
                line,
                True,
                config.WHITE
            )

            screen.blit(
                text,
                (10, 10 + i * 24)
            )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()