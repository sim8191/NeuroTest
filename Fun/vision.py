import pygame
import math
import config


# ==============================
# 먹이 감지
# ==============================

def sense(creature, foods):

    # 감지 정보 초기화
    creature.visible_foods = []
    creature.nearest_food = None
    creature.food_distance = creature.vision_range
    creature.food_angle = 0

    for food in foods:

        # 좌표 차이
        dx = food.x - creature.x
        dy = food.y - creature.y

        # 먹이까지의 거리
        distance = math.hypot(dx, dy)

        # 시야 거리 검사
        if distance > creature.vision_range:
            continue

        # 먹이 방향 계산
        target_angle = math.atan2(dy, dx)

        angle_diff = target_angle - creature.angle

        # 각도 정규화
        angle_diff = (
            angle_diff + math.pi
        ) % math.tau - math.pi

        # 시야 각도 검사
        if abs(angle_diff) > creature.vision_angle / 2:
            continue

        # 감지한 먹이 저장
        creature.visible_foods.append(food)

        # 가장 가까운 먹이 저장
        if (
            creature.nearest_food is None
            or distance < creature.food_distance
        ):
            creature.nearest_food = food
            creature.food_distance = distance
            creature.food_angle = angle_diff


# ==============================
# 시야 출력
# ==============================

def draw_vision(creature, screen):

    points = [
        (int(creature.x), int(creature.y))
    ]

    start_angle = (
        creature.angle - creature.vision_angle / 2
    )

    end_angle = (
        creature.angle + creature.vision_angle / 2
    )

    segments = 30

    # 부채꼴 좌표 생성
    for i in range(segments + 1):

        angle = start_angle + (
            end_angle - start_angle
        ) * i / segments

        x = (
            creature.x
            + math.cos(angle) * creature.vision_range
        )

        y = (
            creature.y
            + math.sin(angle) * creature.vision_range
        )

        points.append((int(x), int(y)))

    # 시야 테두리
    pygame.draw.polygon(
        screen,
        config.VISION_COLOR,
        points,
        1
    )

    # 가장 가까운 먹이 연결선
    if creature.nearest_food is not None:

        pygame.draw.line(
            screen,
            config.TARGET_COLOR,
            (int(creature.x), int(creature.y)),
            (
                creature.nearest_food.x,
                creature.nearest_food.y
            ),
            1
        )