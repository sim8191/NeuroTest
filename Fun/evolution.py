import random
import config
import genetics

from creature import Creature


class Evolution:

    def __init__(self):

        self.generation = 1

        # 사망한 개체 기록
        self.dead_creatures = []

        # 이전 세대 최고 점수
        self.last_best_score = 0

        # 전체 세대 최고 점수
        self.best_score = 0

        # 세대별 기록
        self.history = []

    # ==============================
    # 사망 개체 기록
    # ==============================

    def record_dead(self, creature):

        self.dead_creatures.append(creature)

    # ==============================
    # 다음 세대 생성
    # ==============================

    def next_generation(self, survivors):

        # 사망 개체와 생존 개체 통합
        population = self.dead_creatures + survivors

        # 점수가 높은 순서대로 정렬
        population.sort(
            key=lambda creature: creature.score,
            reverse=True
        )

        # 우수 개체 선발
        parents = population[:config.PARENT_COUNT]

        # 세대 최고 점수 기록
        self.last_best_score = parents[0].score

        self.best_score = max(
            self.best_score,
            self.last_best_score
        )

        # 세대별 통계 저장
        self.history.append({
            "generation": self.generation,
            "best_score": self.last_best_score,
            "average_score": sum(
                creature.score
                for creature in population
            ) / len(population)
        })

        new_population = []

        # 최우수 개체의 두뇌 원본 보존
        best_brain = genetics.clone_brain(
            parents[0].brain
        )

        new_population.append(
            Creature(brain=best_brain)
        )

        # 나머지 생명체 생성
        while len(new_population) < config.CREATURE_COUNT:

            # 우수 개체 중 부모 선택
            parent = random.choice(parents)

            # 부모 두뇌 복제 및 돌연변이
            child_brain = genetics.create_child_brain(
                parent.brain
            )

            new_population.append(
                Creature(brain=child_brain)
            )

        # 사망 기록 초기화
        self.dead_creatures = []

        # 세대 증가
        self.generation += 1

        return new_population