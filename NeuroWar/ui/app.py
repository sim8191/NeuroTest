from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pygame

from match_series import MatchResult, MatchSeries
from settings.display_config import RENDER_FPS, get_resolution_options
from ui.battle_screen import BattleScreen, draw_battle
from ui.menus import CANVAS_SIZE, Button, button_rect, draw_menu, menu_buttons
from ui.settings_screen import (
    PREFERENCES_PATH,
    SETTING_ACTIONS,
    Preferences,
    SettingsScreen,
    load_preferences,
    save_preferences,
)
from ui.strings import LABELS
from ui.training_screen import TrainingScreen


# Pygame 창, 메뉴에서 선택한 화면과 적용된 설정을 관리한다.
class WindowApp:
    # 현재 모니터와 저장된 설정에 맞춰 창을 열고 메인 메뉴를 준비한다.
    def __init__(
        self, app_name: str, language_override: str | None,
        make_series: Callable[[], MatchSeries],
        on_start: Callable[[MatchSeries, str], None],
        on_result: Callable[[MatchSeries, MatchResult, str], None],
        preferences_path: Path = PREFERENCES_PATH,
    ) -> None:
        self.app_name = app_name
        self.make_series = make_series
        self.on_start = on_start
        self.on_result = on_result
        self.preferences_path = preferences_path
        desktop = pygame.display.get_desktop_sizes()[0]
        self.resolutions = tuple(get_resolution_options(*desktop)) or (desktop,)
        self.preferences = load_preferences(self.resolutions, preferences_path)
        if language_override is not None:
            self.preferences = replace(self.preferences, language=language_override)
        self.window = self.open_display(self.preferences)
        pygame.display.set_caption(app_name)
        self.canvas = pygame.Surface(CANVAS_SIZE)
        fonts = "malgun gothic,noto sans cjk kr,arial"
        self.title_font = pygame.font.SysFont(fonts, 34, bold=True)
        self.body_font = pygame.font.SysFont(fonts, 20)
        self.battle_font = pygame.font.SysFont(fonts, 18)
        self.screen = "main"
        self.focused = 0
        self.notice = ""
        self.settings = SettingsScreen(self.preferences, self.resolutions)
        self.training = TrainingScreen()
        self.battle: BattleScreen | None = None

    # 선택한 해상도와 창 모드로 Pygame 표면을 설정한다.
    @staticmethod
    def open_display(preferences: Preferences) -> pygame.Surface:
        flags = pygame.FULLSCREEN if preferences.fullscreen else pygame.RESIZABLE
        return pygame.display.set_mode(preferences.resolution, flags)

    # 화면이 바뀌면 선택 위치와 임시 편집 상태를 초기화한다.
    def go_to(self, screen: str) -> None:
        if self.screen == "training" and screen != "training":
            self.training.paused = True
        self.screen = screen
        self.focused = 0
        self.notice = ""
        if screen == "settings":
            self.settings = SettingsScreen(self.preferences, self.resolutions)
        if screen == "battle":
            language = self.preferences.language
            self.battle = BattleScreen(
                self.make_series(), LABELS[language],
                lambda series: self.on_start(series, language),
                lambda series, result: self.on_result(series, result, language),
            )
        else:
            self.battle = None

    # 현재 화면에 표시되는 버튼을 반환한다.
    def buttons(self) -> list[Button]:
        language = self.preferences.language
        labels = LABELS[language]
        if self.screen == "settings":
            return self.settings.buttons(labels)
        if self.screen == "training":
            return self.training.buttons(labels)
        return menu_buttons(self.screen, labels)

    # 설정을 적용하고 저장에 실패하면 이전 창 모드를 복원한다.
    def apply_settings(self) -> None:
        draft = self.settings.draft
        previous = self.preferences
        display_changed = (draft.resolution, draft.fullscreen) != (previous.resolution, previous.fullscreen)
        changed = False
        try:
            if display_changed:
                self.window = self.open_display(draft)
                changed = True
            save_preferences(draft, self.preferences_path)
        except (OSError, pygame.error) as error:
            if changed:
                self.window = self.open_display(previous)
            self.notice = LABELS[previous.language]["settings_error"].format(error=error)
            return
        self.preferences = draft
        self.notice = LABELS[draft.language]["applied"]

    # 선택된 메뉴 버튼을 열거나 설정값을 바꾼다.
    def activate(self, action: str, direction: int = 1) -> bool:
        if action == "quit":
            return False
        if action == "back":
            self.go_to("main")
        elif self.screen == "settings":
            if action == "apply":
                self.apply_settings()
            elif action in SETTING_ACTIONS:
                self.settings.change(action, direction)
                self.notice = ""
        elif self.screen == "training":
            self.training.activate(action)
            self.focused = min(self.focused, len(self.buttons()) - 1)
        else:
            self.go_to(action)
        return True

    # 창 비율을 유지하면서 기준 그림을 표시할 영역을 정한다.
    def viewport(self) -> pygame.Rect:
        return self.canvas.get_rect().fit(self.window.get_rect())

    # 실제 창의 마우스 좌표를 메뉴 기준 좌표로 바꾼다.
    def hit_button(self, position: tuple[int, int], count: int) -> int | None:
        viewport = self.viewport()
        if not viewport.collidepoint(position) or viewport.width < 1 or viewport.height < 1:
            return None
        x = (position[0] - viewport.left) * CANVAS_SIZE[0] / viewport.width
        y = (position[1] - viewport.top) * CANVAS_SIZE[1] / viewport.height
        return next((index for index in range(count) if button_rect(index).collidepoint(x, y)), None)

    # 창 닫기·Esc는 공통 처리하고 나머지 입력을 해당 화면에 전달한다.
    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.QUIT:
            if self.screen == "main":
                return False
            self.go_to("main")
            return True
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.screen != "main":
                self.go_to("main")
            return True
        if self.battle is not None:
            if event.type == pygame.KEYDOWN:
                self.battle.handle_key(event.key)
            return True

        buttons = self.buttons()
        self.focused = min(self.focused, len(buttons) - 1)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
                backwards = event.key == pygame.K_UP or (
                    event.key == pygame.K_TAB and event.mod & pygame.KMOD_SHIFT
                )
                self.focused = (self.focused + (-1 if backwards else 1)) % len(buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                return self.activate(buttons[self.focused].action)
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                action = buttons[self.focused].action
                if self.screen == "settings" and action in SETTING_ACTIONS:
                    return self.activate(action, -1 if event.key == pygame.K_LEFT else 1)
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            index = self.hit_button(event.pos, len(buttons))
            if index is not None:
                self.focused = index
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    return self.activate(buttons[index].action)
        return True

    # 현재 화면을 그려 실제 창 크기에 맞게 표시한다.
    def draw(self) -> None:
        labels = LABELS[self.preferences.language]
        if self.battle is not None:
            draw_battle(self.canvas, self.battle, self.battle_font)
        elif self.screen == "training":
            self.training.draw(
                self.canvas, self.preferences.language, labels, self.focused,
                self.title_font, self.body_font,
            )
        else:
            title = self.app_name if self.screen == "main" else labels[self.screen]
            help_key = "settings_controls" if self.screen == "settings" else "menu_controls"
            draw_menu(
                self.canvas, title, self.buttons(), self.focused,
                self.title_font, self.body_font, labels[help_key], self.notice,
            )

        viewport = self.viewport()
        self.window.fill((9, 13, 18))
        if viewport.size == CANVAS_SIZE:
            self.window.blit(self.canvas, viewport)
        elif viewport.width > 0 and viewport.height > 0:
            scaled = pygame.transform.smoothscale(self.canvas, viewport.size)
            self.window.blit(scaled, viewport)
        pygame.display.flip()


# 하나의 이벤트 루프로 메뉴와 전투 화면을 실행한다.
def run_window(
    app_name: str, language_override: str | None, make_series: Callable[[], MatchSeries],
    on_start: Callable[[MatchSeries, str], None],
    on_result: Callable[[MatchSeries, MatchResult, str], None],
) -> None:
    pygame.display.init()
    pygame.font.init()
    try:
        app = WindowApp(app_name, language_override, make_series, on_start, on_result)
        clock = pygame.time.Clock()
        while True:
            frame_seconds = clock.tick(RENDER_FPS) / 1000
            for event in pygame.event.get():
                if not app.handle_event(event):
                    return
            if app.battle is not None:
                app.battle.advance(frame_seconds)
            elif app.screen == "training":
                app.training.advance()
            app.draw()
    finally:
        pygame.quit()
