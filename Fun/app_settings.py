import json

from pathlib import Path


# ==============================
# 프로그램 설정 파일 경로
# ==============================

BASE_DIRECTORY = Path(__file__).resolve().parent

SETTINGS_DIRECTORY = BASE_DIRECTORY / "settings"

SETTINGS_FILE = (
    SETTINGS_DIRECTORY / "app_settings.json"
)


# ==============================
# 프로그램 기본 환경 설정
# ==============================
# 선택 가능한 화면 해상도
RESOLUTION_OPTIONS = {
    "기본 (1000 x 700)": (1000, 700),
    "HD (1280 x 720)": (1280, 720),
    "HD+ (1600 x 900)": (1600, 900),
    "FHD (1920 x 1080)": (1920, 1080),
    "QHD (2560 x 1440)": (2560, 1440),
    "UHD (3840 x 2160)": (3840, 2160)
}

DEFAULT_SETTINGS = {
    
    # 화면 설정
    "window_width": 1000,
    "window_height": 700,
    "fullscreen": False,
    "render_fps": 60,
    "ui_scale": 1.0,

    # 시뮬레이션 표시 설정
    "show_vision": True,
    "show_score": True,
    "show_energy": True,
    "show_trail": False,
    "show_statistics": True,

    # 프로그램 실행 설정
    "default_speed": 1,
    "headless_mode": False,

    # 저장 설정
    "auto_save": True,
    "auto_save_interval": 1,
    "backup_count": 3,
    "save_directory": "saves",

    # 기타 설정
    "language": "ko"

}


# ==============================
# 환경 설정 관리 클래스
# ==============================

class AppSettings:

    def __init__(self):

        self.settings = DEFAULT_SETTINGS.copy()

        self.load()


    # ==============================
    # 환경 설정 불러오기
    # ==============================

    def load(self):

        self.settings = DEFAULT_SETTINGS.copy()

        # 설정 파일이 없으면 기본 설정 생성
        if not SETTINGS_FILE.exists():

            self.save()

            return self.settings.copy()

        try:

            with open(
                SETTINGS_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                loaded_settings = json.load(file)

            if not isinstance(loaded_settings, dict):

                raise ValueError(
                    "Invalid settings format"
                )

            # 기존 설정값 불러오기
            for key in DEFAULT_SETTINGS:

                if key in loaded_settings:

                    value = loaded_settings[key]

                    if self.validate(key, value):

                        self.settings[key] = value

        except (OSError, ValueError) as error:

            print(f"[SETTINGS LOAD ERROR] {error}")

            # 오류 발생 시 기본 설정 사용
            self.settings = DEFAULT_SETTINGS.copy()

        return self.settings.copy()


    # ==============================
    # 환경 설정 저장
    # ==============================

    def save(self):

        SETTINGS_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_file = SETTINGS_FILE.with_suffix(".tmp")

        with open(
            temp_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.settings,
                file,
                ensure_ascii=False,
                indent=4,
                allow_nan=False
            )

        # 저장 완료 후 기존 파일 교체
        temp_file.replace(SETTINGS_FILE)

        print("[SETTINGS] Saved")

        return SETTINGS_FILE


    # ==============================
    # 개별 설정값 조회
    # ==============================

    def get(self, key):

        if key not in DEFAULT_SETTINGS:

            raise KeyError(
                f"Unknown setting: {key}"
            )

        return self.settings[key]


    # ==============================
    # 개별 설정값 변경
    # ==============================

    def set(self, key, value):

        if key not in DEFAULT_SETTINGS:

            raise KeyError(
                f"Unknown setting: {key}"
            )

        if not self.validate(key, value):

            raise ValueError(
                f"Invalid setting: {key} = {value}"
            )

        self.settings[key] = value


    # ==============================
    # 여러 설정값 변경
    # ==============================

    def update(self, values):

        # 모든 값이 정상인지 먼저 검사
        for key, value in values.items():

            if key not in DEFAULT_SETTINGS:

                raise KeyError(
                    f"Unknown setting: {key}"
                )

            if not self.validate(key, value):

                raise ValueError(
                    f"Invalid setting: {key} = {value}"
                )

        # 검사 완료 후 설정 적용
        self.settings.update(values)


    # ==============================
    # 전체 설정값 조회
    # ==============================

    def get_all(self):

        return self.settings.copy()


    # ==============================
    # 기본 설정값 조회
    # ==============================

    def get_defaults(self):

        return DEFAULT_SETTINGS.copy()


    # ==============================
    # 기본 설정 복원
    # ==============================

    def reset(self):

        self.settings = DEFAULT_SETTINGS.copy()


    # ==============================
    # 설정값 유효성 검사
    # ==============================

    def validate(self, key, value):

        if key not in DEFAULT_SETTINGS:

            return False

        default_value = DEFAULT_SETTINGS[key]

        # Boolean 검사
        if isinstance(default_value, bool):

            return type(value) is bool

        # 정수 검사
        if isinstance(default_value, int):

            if type(value) is not int:

                return False

        # 실수 검사
        elif isinstance(default_value, float):

            if type(value) not in (int, float):

                return False

        # 문자열 검사
        elif isinstance(default_value, str):

            if not isinstance(value, str):

                return False

        # 화면 가로
        if key == "window_width":

            return 640 <= value <= 7680

        # 화면 세로
        if key == "window_height":

            return 480 <= value <= 4320

        # 렌더링 FPS
        if key == "render_fps":

            return 15 <= value <= 240

        # UI 크기
        if key == "ui_scale":

            return 0.5 <= value <= 3.0

        # 기본 실행 배속
        if key == "default_speed":

            return value in (1, 2, 5, 10, 50)

        # 자동 저장 주기
        if key == "auto_save_interval":

            return 1 <= value <= 1000

        # 백업 개수
        if key == "backup_count":

            return 0 <= value <= 100

        # 저장 경로
        if key == "save_directory":

            return bool(value.strip())

        # 언어 설정
        if key == "language":

            return value in ("ko", "en")

        return True