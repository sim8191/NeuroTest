from dataclasses import dataclass

import pygame


CANVAS_SIZE = (1280, 720)
BACKGROUND = (15, 22, 30)
PANEL = (24, 35, 45)
TEXT = (236, 243, 248)
MUTED = (175, 193, 207)
ACCENT = (107, 191, 244)


# 각 화면에 표시할 버튼과 해당 동작을 정의한다.
@dataclass(frozen=True)
class Button:
    action: str
    label: str
    value: str = ""


# 메인 메뉴와 경기 시작 하위 메뉴의 버튼을 구성한다.
def menu_buttons(screen: str, labels: dict[str, str]) -> list[Button]:
    actions = ("play", "settings", "quit") if screen == "main" else ("battle", "training", "back")
    return [Button(action, labels[action]) for action in actions]


# 버튼의 화면 위치를 계산하며 그리기와 마우스 판정이 같은 위치를 사용한다.
def button_rect(index: int) -> pygame.Rect:
    return pygame.Rect(380, 185 + index * 65, 520, 54)


# 동일한 메뉴 레이아웃에 현재 화면과 선택된 버튼을 표시한다.
def draw_menu(
    canvas: pygame.Surface, title: str, buttons: list[Button], focused: int,
    title_font: pygame.font.Font, body_font: pygame.font.Font, controls: str, notice: str = "",
) -> None:
    canvas.fill(BACKGROUND)
    panel = pygame.Rect(340, 55, 600, 610)
    pygame.draw.rect(canvas, PANEL, panel, border_radius=18)
    pygame.draw.rect(canvas, (54, 74, 91), panel, width=1, border_radius=18)
    pygame.draw.line(canvas, ACCENT, (380, 153), (900, 153), 2)
    canvas.blit(title_font.render(title, True, TEXT), (380, 91))
    for index, button in enumerate(buttons):
        rect = button_rect(index)
        selected = index == focused
        pygame.draw.rect(canvas, (42, 66, 87) if selected else (30, 46, 60), rect, border_radius=8)
        if selected:
            pygame.draw.rect(canvas, ACCENT, rect, width=2, border_radius=8)
        label_image = body_font.render(button.label, True, TEXT)
        canvas.blit(label_image, label_image.get_rect(midleft=(rect.left + 18, rect.centery)))
        if button.value:
            value_image = body_font.render(button.value, True, ACCENT)
            canvas.blit(value_image, value_image.get_rect(midright=(rect.right - 18, rect.centery)))
    if notice:
        image = body_font.render(notice, True, ACCENT)
        if image.get_width() > 520:
            scaled_height = max(1, round(image.get_height() * 520 / image.get_width()))
            image = pygame.transform.smoothscale(image, (520, scaled_height))
        canvas.blit(image, (380, 578))
    canvas.blit(body_font.render(controls, True, MUTED), (380, 625))
