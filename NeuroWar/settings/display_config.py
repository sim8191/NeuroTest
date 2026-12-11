# Window and rendering
WINDOW_WIDTH = [1280, 1920, 2560, 3840]
WINDOW_HEIGHT = [720, 1080, 1440, 2160]

RENDER_FPS = 60
FULLSCREEN = False
UI_SCALE = 1.0

# Display options
SHOW_VISION = True
SHOW_HEALTH = True
SHOW_STATISTICS = True

# Colors
BACKGROUND_COLOR = (20, 25, 30)

BLUE_TEAM_COLOR = (70, 150, 255)
RED_TEAM_COLOR = (255, 80, 80)

HEALTH_COLOR = (70, 220, 100)
VISION_COLOR = (70, 90, 110)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# 화면 해상도 검증 
def get_resolution_options(
    desktop_width: int, desktop_height: int,
) -> list[tuple[int, int]]:
    """Return the resolution presets that fit within the desktop."""
    return [
        (width, height)
        for width, height in zip(WINDOW_WIDTH, WINDOW_HEIGHT, strict=True)
        if width <= desktop_width and height <= desktop_height
    ]
