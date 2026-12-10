import pygame
import random
import math
import config
import vision

from brain import Brain


class Creature:

    def __init__(self, brain=None):

        # 위치
        self.x = random.uniform(10, config.WIDTH - 10)
        self.y = random.uniform(10, config.HEIGHT - 10)

        # 생존 관련 변수
        self.energy = config.MAX_ENERGY
        self.alive = True
        self.food_eaten = 0
        self.score = 0

        # 생존 시간
        self.survival_time = 0.0

        # 이동 관련 변수
        self.radius = 6
        self.speed = 2
        self.angle = random.uniform(0, math.tau)

        # 시야 관련 변수
        self.vision_range = config.VISION_RANGE
        self.vision_angle = math.radians(
            config.VISION_ANGLE
        )

        # 감지 정보
        self.visible_foods = []
        self.nearest_food = None
        self.food_distance = self.vision_range
        self.food_angle = 0

        # 인공신경망 생성 또는 계승
        self.brain = brain if brain is not None else Brain()

    # ==============================
    # 상태 업데이트
    # ==============================

    def update(self, dt, foods):

        # 주변 먹이 감지
        vision.sense(self, foods)

        # 실제 생존한 시간 계산
        alive_dt = min(
            dt,
            self.energy / config.ENERGY_CONSUMPTION
        )

        # 생존 시간 증가
        self.survival_time += alive_dt

        # 생존 보상 지급
        self.score += config.SURVIVAL_REWARD * alive_dt

        # 에너지 소모
        self.energy -= config.ENERGY_CONSUMPTION * dt

        # 사망 처리
        if self.energy <= 0:
            self.energy = 0
            self.alive = False
            return

        self.move()
        self.eat(foods)

    # ==============================
    # 인공신경망 입력 정보
    # ==============================

    def get_inputs(self):

        # 먹이 존재 여부
        food_detected = (
            1.0 if self.nearest_food is not None else 0.0
        )

        # 먹이 거리 정규화
        food_distance = (
            self.food_distance / self.vision_range
        )

        # 먹이 방향 정규화
        food_angle = (
            self.food_angle / (self.vision_angle / 2)
        )

        # 감지한 먹이 개수 정규화
        food_count = (
            len(self.visible_foods) / config.FOOD_COUNT
        )

        # 현재 에너지 정규화
        energy = self.energy / config.MAX_ENERGY

        return [
            food_detected,
            food_distance,
            food_angle,
            food_count,
            energy
        ]

    # ==============================
    # 이동
    # ==============================

    def move(self):

        # 감각 정보 가져오기
        inputs = self.get_inputs()

        # 인공신경망을 통한 행동 결정
        rotation, speed = self.brain.forward(inputs)

        # 회전 방향 결정
        self.angle += rotation * 0.15

        # 이동 속도 결정
        current_speed = self.speed * speed

        # 현재 방향으로 이동
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

        # 좌우 경계 처리
        if (
            self.x < self.radius
            or self.x > config.WIDTH - self.radius
        ):
            self.angle = math.pi - self.angle

        # 상하 경계 처리
        if (
            self.y < self.radius
            or self.y > config.HEIGHT - self.radius
        ):
            self.angle = -self.angle

        # 화면 밖으로 나가지 않도록 제한
        self.x = max(
            self.radius,
            min(config.WIDTH - self.radius, self.x)
        )

        self.y = max(
            self.radius,
            min(config.HEIGHT - self.radius, self.y)
        )

    # ==============================
    # 먹이 섭취
    # ==============================

    def eat(self, foods):

        for food in foods:

            distance = math.hypot(
                self.x - food.x,
                self.y - food.y
            )

            if distance <= self.radius + food.radius:

                # 에너지 회복
                self.energy = min(
                    config.MAX_ENERGY,
                    self.energy + config.FOOD_ENERGY
                )

                # 먹이 섭취 횟수 증가
                self.food_eaten += 1

                # 먹이 섭취 보상
                self.score += 1

                # 먹이 제거
                foods.remove(food)

                break

    # ==============================
    # 생명체 출력
    # ==============================

    def draw(self, screen, score_font):

        # 시야 출력
        if config.SHOW_VISION:
            vision.draw_vision(self, screen)

        # 생명체 몸체
        pygame.draw.circle(
            screen,
            config.CREATURE_COLOR,
            (int(self.x), int(self.y)),
            self.radius
        )

        # 바라보는 방향
        end_x = self.x + math.cos(self.angle) * 12
        end_y = self.y + math.sin(self.angle) * 12

        pygame.draw.line(
            screen,
            config.CREATURE_COLOR,
            (self.x, self.y),
            (end_x, end_y),
            2
        )

        if config.SHOW_ENERGY:
            self.draw_energy(screen)

        if config.SHOW_SCORE:
            self.draw_score(screen, score_font)

    # ==============================
    # 에너지 바 출력
    # ==============================

    def draw_energy(self, screen):

        bar_width = 20
        bar_height = 4

        bar_x = int(self.x - bar_width / 2)
        bar_y = int(self.y - 14)

        energy_ratio = self.energy / config.MAX_ENERGY

        # 에너지 바 배경
        pygame.draw.rect(
            screen,
            (70, 70, 70),
            (bar_x, bar_y, bar_width, bar_height)
        )

        # 현재 에너지
        pygame.draw.rect(
            screen,
            config.FOOD_COLOR,
            (
                bar_x,
                bar_y,
                int(bar_width * energy_ratio),
                bar_height
            )
        )

    # ==============================
    # 점수 출력
    # ==============================

    def draw_score(self, screen, score_font):

        score_text = score_font.render(
            f"{self.score:.1f}",
            True,
            config.WHITE
        )

        screen.blit(
            score_text,
            (
                int(self.x - score_text.get_width() / 2),
                int(self.y - 30)
            )
        )