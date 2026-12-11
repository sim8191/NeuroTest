from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from settings.display_config import FULLSCREEN
from settings.language_config import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES
from settings.storage_config import SAVE_DIRECTORY
from ui.menus import Button
from ui.strings import LANGUAGE_NAMES


PREFERENCES_PATH = Path(__file__).resolve().parents[1] / SAVE_DIRECTORY / "preferences.json"
SETTING_ACTIONS = {"language", "resolution", "mode"}


# 사용자가 선택한 화면 모드와 언어를 저장한다.
@dataclass(frozen=True)
class Preferences:
    language: str
    resolution: tuple[int, int]
    fullscreen: bool


# 저장된 값을 읽고 현재 모니터에서 지원하지 않는 해상도에는 기본값을 적용한다.
def load_preferences(
    resolutions: tuple[tuple[int, int], ...], path: Path = PREFERENCES_PATH,
) -> Preferences:
    defaults = Preferences(DEFAULT_LANGUAGE, resolutions[0], FULLSCREEN)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return defaults
    if not isinstance(data, dict):
        return defaults

    language = data.get("language")
    fullscreen = data.get("fullscreen")
    raw_resolution = data.get("resolution")
    resolution = defaults.resolution
    if (
        isinstance(raw_resolution, list) and len(raw_resolution) == 2
        and all(type(value) is int for value in raw_resolution)
        and tuple(raw_resolution) in resolutions
    ):
        resolution = tuple(raw_resolution)
    return Preferences(
        language if language in SUPPORTED_LANGUAGES else defaults.language,
        resolution,
        fullscreen if isinstance(fullscreen, bool) else defaults.fullscreen,
    )


# 임시 파일을 같은 폴더에 쓴 뒤 교체해 정상적인 이전 설정을 보존한다.
def save_preferences(preferences: Preferences, path: Path = PREFERENCES_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            temporary_path = Path(file.name)
            json.dump(asdict(preferences), file, ensure_ascii=False, indent=2)
            file.write("\n")
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


# 설정 화면이 열려 있는 동안 아직 적용하지 않은 값을 관리한다.
class SettingsScreen:
    # 현재 설정을 복사해 취소할 수 있는 편집 상태를 만든다.
    def __init__(self, preferences: Preferences, resolutions: tuple[tuple[int, int], ...]) -> None:
        self.draft = preferences
        self.resolutions = resolutions

    # 키나 버튼으로 선택 항목의 값을 순환한다.
    def change(self, action: str, direction: int) -> None:
        if action == "language":
            index = SUPPORTED_LANGUAGES.index(self.draft.language)
            language = SUPPORTED_LANGUAGES[(index + direction) % len(SUPPORTED_LANGUAGES)]
            self.draft = replace(self.draft, language=language)
        elif action == "resolution":
            index = self.resolutions.index(self.draft.resolution)
            resolution = self.resolutions[(index + direction) % len(self.resolutions)]
            self.draft = replace(self.draft, resolution=resolution)
        elif action == "mode":
            self.draft = replace(self.draft, fullscreen=not self.draft.fullscreen)

    # 편집 중인 값과 적용·복귀 버튼을 표시한다.
    def buttons(self, labels: dict[str, str]) -> list[Button]:
        width, height = self.draft.resolution
        mode = labels["fullscreen"] if self.draft.fullscreen else labels["windowed"]
        return [
            Button("language", labels["language"], f"‹  {LANGUAGE_NAMES[self.draft.language]}  ›"),
            Button("resolution", labels["resolution"], f"‹  {width} × {height}  ›"),
            Button("mode", labels["mode"], f"‹  {mode}  ›"),
            Button("apply", labels["apply"]),
            Button("back", labels["back"]),
        ]
