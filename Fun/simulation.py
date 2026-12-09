import config

from creature import Creature
from food import Food
from evolution import Evolution


class Simulation:

    def __init__(self):

        self.evolution = Evolution()

        self.creatures = [
            Creature()
            for _ in range(config.CREATURE_COUNT)
        ]

        self.foods = [
            Food()
            for _ in range(config.FOOD_COUNT)
        ]

        self.generation_timer = 0.0
        self.food_spawn_timer = 0.0

    # ==============================
    # 시뮬레이션 업데이트
    # ==============================

    def update(self, dt):

        self.generation_timer += dt

        # 생명체 업데이트
        for creature in self.creatures:
            creature.update(dt, self.foods)

        self.process_deaths()

        # 세대 교체 검사
        if (
            len(self.creatures) == 0
            or self.generation_timer >= config.GENERATION_TIME
        ):
            self.next_generation()
            return

        self.spawn_food(dt)

    # ==============================
    # 사망 및 경쟁 보상 처리
    # ==============================

    def process_deaths(self):

        dead_count = 0

        for creature in self.creatures:

            if not creature.alive:

                self.evolution.record_dead(creature)

                dead_count += 1

        # 사망 개체 제거
        self.creatures = [
            creature
            for creature in self.creatures
            if creature.alive
        ]

        # 생존 개체에게 경쟁 보상 지급
        if dead_count > 0:

            for creature in self.creatures:
                creature.score += dead_count

    # ==============================
    # 먹이 생성
    # ==============================

    def spawn_food(self, dt):

        self.food_spawn_timer += dt

        if (
            self.food_spawn_timer
            >= config.FOOD_SPAWN_INTERVAL
        ):

            if len(self.foods) < config.FOOD_COUNT:
                self.foods.append(Food())

            self.food_spawn_timer -= (
                config.FOOD_SPAWN_INTERVAL
            )

    # ==============================
    # 세대 교체
    # ==============================

    def next_generation(self):

        self.creatures = self.evolution.next_generation(
            self.creatures
        )

        self.foods = [
            Food()
            for _ in range(config.FOOD_COUNT)
        ]

        self.generation_timer = 0.0
        self.food_spawn_timer = 0.0