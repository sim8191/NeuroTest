import config
import storage

from creature import Creature
from food import Food
from evolution import Evolution


class Simulation:

    def __init__(self, save_name, load=False):

        self.save_name = save_name

        self.evolution = Evolution()

        self.generation_timer = 0.0
        self.food_spawn_timer = 0.0

        # 저장 데이터 불러오기
        if load:

            self.load()

        # 새로운 시뮬레이션 생성
        else:

            self.creatures = [
                Creature()
                for _ in range(config.CREATURE_COUNT)
            ]

        # 초기 먹이 생성
        self.foods = [
            Food()
            for _ in range(config.FOOD_COUNT)
        ]

        # 현재 세대 전체 개체군 보관
        self.generation_population = self.creatures.copy()

        # 새로운 실험 초기 저장
        if not load:

            self.save()

    # ==============================
    # 시뮬레이션 업데이트
    # ==============================

    def update(self, dt):

        self.generation_timer += dt

        for creature in self.creatures:
            creature.update(dt, self.foods)

        self.process_deaths()

        # 모든 개체가 사망하면 즉시 세대 교체
        if len(self.creatures) == 0:

            self.next_generation()
            return

        # 제한시간이 설정된 경우에만 시간 검사
        if config.GENERATION_TIME is not None:

            if self.generation_timer >= config.GENERATION_TIME:

                self.next_generation()
                return

        self.spawn_food(dt)

    # ==============================
    # 사망 및 경쟁 보상 처리
    # ==============================

    def process_deaths(self):

        dead_count = 0

        # 사망 개체 기록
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

        # 다음 세대 생성
        self.creatures = self.evolution.next_generation(
            self.creatures
        )

        # 새로운 세대 전체 개체군 보관
        self.generation_population = self.creatures.copy()

        # 먹이 초기화
        self.foods = [
            Food()
            for _ in range(config.FOOD_COUNT)
        ]

        # 타이머 초기화
        self.generation_timer = 0.0
        self.food_spawn_timer = 0.0

        # 세대 교체 시 자동 저장
        if config.AUTO_SAVE:

            self.save()

    # ==============================
    # 시뮬레이션 저장
    # ==============================

    def save(self):

        path = storage.save_simulation(
            self.save_name,
            self.evolution,
            self.generation_population
        )

        print(
            f"[SAVE] {self.save_name} "
            f"| Generation: {self.evolution.generation}"
        )

        return path

    # ==============================
    # 시뮬레이션 불러오기
    # ==============================

    def load(self):

        data, brains = storage.load_simulation(
            self.save_name
        )

        # 세대 정보 복원
        self.evolution.generation = data["generation"]

        # 전체 최고 점수 복원
        self.evolution.best_score = data["best_score"]

        # 이전 세대 최고 점수 복원
        self.evolution.last_best_score = data["last_best_score"]

        # 학습 기록 복원
        self.evolution.history = data["history"]

        # 사망 개체 기록 초기화
        self.evolution.dead_creatures = []

        # 저장된 두뇌로 개체 생성
        self.creatures = [
            Creature(brain=brain)
            for brain in brains
        ]

        print(
            f"[LOAD] {self.save_name} "
            f"| Generation: {self.evolution.generation}"
        )