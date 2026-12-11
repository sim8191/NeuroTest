from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from ui.menus import ACCENT, MUTED, TEXT, Button, draw_menu
from ui.strings import UNIT_NAMES

if TYPE_CHECKING:
    from training.individual import InfantryTrainer


TICKS_PER_FRAME = 32


# 일반 보병의 학습을 제어하고 현재 비교와 최종 결과를 표시한다.
class TrainingScreen:
    # 화면을 열어도 시작 버튼을 누르기 전까지 신경망을 생성하지 않는다.
    def __init__(self) -> None:
        self.trainer: InfantryTrainer | None = None
        self.paused = False

    # 학습 중인지에 따라 시작, 일시 정지, 재개, 중단 버튼을 표시한다.
    def buttons(self, labels: dict[str, str]) -> list[Button]:
        if self.trainer is not None and self.trainer.simulation is not None:
            toggle = labels["training_resume"] if self.paused else labels["training_pause"]
            return [Button("toggle_training", toggle), Button("stop_training", labels["training_stop"]),
                    Button("back", labels["back"])]
        return [Button("toggle_training", labels["training_start"]), Button("back", labels["back"])]

    # 학습을 시작하거나 일시 정지하고, 중단하면 마지막으로 채택한 신경망을 유지한다.
    def activate(self, action: str) -> None:
        if action == "stop_training" and self.trainer is not None:
            self.trainer.cancel()
            self.paused = False
        if action != "toggle_training":
            return
        if self.trainer is None:
            from training.individual import InfantryTrainer

            self.trainer = InfantryTrainer()
        if self.trainer.simulation is None:
            self.trainer.start()
            self.paused = False
        else:
            self.paused = not self.paused

    # 프레임당 처리할 틱을 제한해 학습 중에도 메뉴와 버튼이 응답하게 한다.
    def advance(self) -> None:
        trainer = self.trainer
        if self.paused or trainer is None:
            return
        for _ in range(TICKS_PER_FRAME):
            if trainer.simulation is None:
                break
            trainer.step()

    # 경기별 유효 피해, 남은 체력과 후보 채택 여부를 화면에 그린다.
    def draw(
        self, canvas: pygame.Surface, language: str, labels: dict[str, str], focused: int,
        title_font: pygame.font.Font, body_font: pygame.font.Font,
    ) -> None:
        title = f"{labels['training']} · {UNIT_NAMES['infantry'][language]}"
        buttons = self.buttons(labels)
        draw_menu(
            canvas, title, buttons, min(focused, len(buttons) - 1),
            title_font, body_font, labels["menu_controls"],
        )
        trainer = self.trainer
        status = labels["training_ready"]
        trials = ()
        summary = ""
        if trainer is not None and trainer.simulation is not None:
            trials = tuple(trainer.trials)
            status = labels["training_progress"].format(
                generation=trainer.completed_generations + 1,
                completed=len(trials), state=labels["paused" if self.paused else "running"],
            )
        elif trainer is not None and trainer.last_result is not None:
            result = trainer.last_result
            trials = result.trials
            status = labels["training_result"].format(
                generation=result.generation,
                decision=labels["training_promoted" if result.promoted else "training_kept"],
            )
            summary = labels["training_mean"].format(
                incumbent=result.incumbent_damage, candidate=result.candidate_damage,
            )

        canvas.blit(body_font.render(status, True, ACCENT), (380, 382))
        for index, trial in enumerate(trials):
            row = labels["training_trial"].format(
                model=labels[trial.model], side=labels[trial.side], damage=trial.damage,
                health=trial.remaining_health, opponent=trial.opponent_health,
            )
            canvas.blit(body_font.render(row, True, TEXT), (380, 419 + index * 33))
        if summary:
            canvas.blit(body_font.render(summary, True, MUTED), (380, 570))
