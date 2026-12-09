import tkinter as tk

from tkinter import ttk, messagebox, filedialog

from app_settings import AppSettings


# ==============================
# GUI 디자인 설정
# ==============================

BACKGROUND_COLOR = "#151B24"
PANEL_COLOR = "#202A36"
BUTTON_COLOR = "#26374B"
BUTTON_HOVER_COLOR = "#354C66"

TEXT_COLOR = "#FFFFFF"
SUB_TEXT_COLOR = "#9BA8B8"
ACCENT_COLOR = "#83B6FF"

FONT = "맑은 고딕"

WINDOW_WIDTH = 650
WINDOW_HEIGHT = 600


class SettingsUI:

    def __init__(self, parent):

        self.parent = parent

        self.settings = AppSettings()

        self.variables = {}

        # 별도의 환경 설정 창 생성
        self.window = tk.Toplevel(parent)

        self.window.title("NeuroTest - 환경 설정")

        self.window.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        )

        self.window.resizable(False, False)

        self.window.configure(
            bg=BACKGROUND_COLOR
        )

        # 메인 메뉴와 연결
        self.window.transient(parent)

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

        self.center_window()

        self.configure_style()

        self.create_variables()

        self.create_layout()

        self.window.grab_set()


    # ==============================
    # 화면 중앙 배치
    # ==============================

    def center_window(self):

        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()

        x = (screen_width - WINDOW_WIDTH) // 2
        y = (screen_height - WINDOW_HEIGHT) // 2

        self.window.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}"
        )


    # ==============================
    # ttk 디자인 설정
    # ==============================

    def configure_style(self):

        style = ttk.Style(self.window)

        style.theme_use("clam")

        style.configure(
            "Settings.TNotebook",
            background=BACKGROUND_COLOR,
            borderwidth=0
        )

        style.configure(
            "Settings.TNotebook.Tab",
            background=BUTTON_COLOR,
            foreground=TEXT_COLOR,
            font=(FONT, 11),
            padding=(18, 10)
        )

        style.map(
            "Settings.TNotebook.Tab",
            background=[
                ("selected", BUTTON_HOVER_COLOR)
            ],
            foreground=[
                ("selected", ACCENT_COLOR)
            ]
        )

        style.configure(
            "Settings.TCombobox",
            fieldbackground=PANEL_COLOR,
            background=BUTTON_COLOR,
            foreground=TEXT_COLOR,
            arrowcolor=TEXT_COLOR,
            padding=5
        )

        style.map(
            "Settings.TCombobox",
            fieldbackground=[
                ("readonly", PANEL_COLOR)
            ],
            foreground=[
                ("readonly", TEXT_COLOR)
            ]
        )


    # ==============================
    # 설정 변수 생성
    # ==============================

    def create_variables(self):

        for key, value in self.settings.get_all().items():

            if type(value) is bool:

                self.variables[key] = tk.BooleanVar(
                    master=self.window,
                    value=value
                )

            else:

                self.variables[key] = tk.StringVar(
                    master=self.window,
                    value=str(value)
                )


    # ==============================
    # 전체 화면 구성
    # ==============================

    def create_layout(self):

        tk.Label(
            self.window,
            text="환경 설정",
            font=(FONT, 24, "bold"),
            bg=BACKGROUND_COLOR,
            fg=ACCENT_COLOR
        ).pack(pady=(20, 5))

        tk.Label(
            self.window,
            text="NeuroTest 프로그램 환경을 설정합니다.",
            font=(FONT, 10),
            bg=BACKGROUND_COLOR,
            fg=SUB_TEXT_COLOR
        ).pack(pady=(0, 15))

        # 하단 버튼 영역
        self.create_bottom_buttons()

        # 환경 설정 탭
        notebook = ttk.Notebook(
            self.window,
            style="Settings.TNotebook"
        )

        notebook.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 10)
        )

        # 탭 생성
        display_tab = self.create_tab(
            notebook, "화면"
        )

        visual_tab = self.create_tab(
            notebook, "표시"
        )

        execution_tab = self.create_tab(
            notebook, "실행"
        )

        save_tab = self.create_tab(
            notebook, "저장"
        )

        other_tab = self.create_tab(
            notebook, "기타"
        )

        # 탭별 설정 구성
        self.create_display_settings(display_tab)

        self.create_visual_settings(visual_tab)

        self.create_execution_settings(execution_tab)

        self.create_save_settings(save_tab)

        self.create_other_settings(other_tab)


    # ==============================
    # 공통 탭 생성
    # ==============================

    def create_tab(self, notebook, title):

        frame = tk.Frame(
            notebook,
            bg=PANEL_COLOR,
            padx=20,
            pady=15
        )

        notebook.add(
            frame,
            text=title
        )

        return frame


    # ==============================
    # 공통 설정 행 생성
    # ==============================

    def create_row(self, parent, title):

        row = tk.Frame(
            parent,
            bg=PANEL_COLOR
        )

        row.pack(
            fill="x",
            pady=7
        )

        tk.Label(
            row,
            text=title,
            font=(FONT, 11),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        ).pack(side="left")

        return row


    # ==============================
    # 공통 입력창 생성
    # ==============================

    def create_entry(self, parent, title, key):

        row = self.create_row(
            parent,
            title
        )

        entry = tk.Entry(
            row,
            textvariable=self.variables[key],
            font=(FONT, 11),
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            relief="flat",
            width=18
        )

        entry.pack(
            side="right",
            ipady=5
        )

        return entry


    # ==============================
    # 공통 선택창 생성
    # ==============================

    def create_combobox(
        self,
        parent,
        title,
        key,
        values
    ):

        row = self.create_row(
            parent,
            title
        )

        combobox = ttk.Combobox(
            row,
            textvariable=self.variables[key],
            values=values,
            state="readonly",
            width=16,
            font=(FONT, 11),
            style="Settings.TCombobox"
        )

        combobox.pack(side="right")

        return combobox


    # ==============================
    # 공통 체크박스 생성
    # ==============================

    def create_checkbox(
        self,
        parent,
        title,
        key
    ):

        checkbox = tk.Checkbutton(
            parent,
            text=title,
            variable=self.variables[key],
            font=(FONT, 11),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            activebackground=PANEL_COLOR,
            activeforeground=ACCENT_COLOR,
            selectcolor=BACKGROUND_COLOR,
            anchor="w",
            cursor="hand2"
        )

        checkbox.pack(
            fill="x",
            pady=7
        )

        return checkbox


    # ==============================
    # 공통 안내 문구 생성
    # ==============================

    def create_description(self, parent, text):

        tk.Label(
            parent,
            text=text,
            font=(FONT, 9),
            bg=PANEL_COLOR,
            fg=SUB_TEXT_COLOR,
            justify="left",
            wraplength=510
        ).pack(
            anchor="w",
            pady=(12, 5)
        )


    # ==============================
    # 공통 버튼 생성
    # ==============================

    def create_button(
        self,
        parent,
        text,
        command
    ):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=(FONT, 10),
            bg=BUTTON_COLOR,
            fg=TEXT_COLOR,
            activebackground=BUTTON_HOVER_COLOR,
            activeforeground=TEXT_COLOR,
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=8
        )

        button.bind(
            "<Enter>",
            lambda event: button.configure(
                bg=BUTTON_HOVER_COLOR
            )
        )

        button.bind(
            "<Leave>",
            lambda event: button.configure(
                bg=BUTTON_COLOR
            )
        )

        return button


    # ==============================
    # 화면 설정
    # ==============================

    def create_display_settings(self, parent):

        self.create_entry(
            parent,
            "화면 가로 (px)",
            "window_width"
        )

        self.create_entry(
            parent,
            "화면 세로 (px)",
            "window_height"
        )

        self.create_checkbox(
            parent,
            "전체 화면",
            "fullscreen"
        )

        self.create_combobox(
            parent,
            "최대 렌더링 FPS",
            "render_fps",
            (30, 60, 120, 144, 240)
        )

        self.create_combobox(
            parent,
            "UI 크기",
            "ui_scale",
            (0.75, 1.0, 1.25, 1.5, 2.0)
        )

        self.create_description(
            parent,
            "화면 크기와 실제 시뮬레이션 맵 크기는 "
            "별도로 관리할 예정입니다."
        )


    # ==============================
    # 표시 설정
    # ==============================

    def create_visual_settings(self, parent):

        self.create_checkbox(
            parent,
            "개체 시야 범위 표시",
            "show_vision"
        )

        self.create_checkbox(
            parent,
            "개체 점수 표시",
            "show_score"
        )

        self.create_checkbox(
            parent,
            "에너지 바 표시",
            "show_energy"
        )

        self.create_checkbox(
            parent,
            "이동 궤적 표시",
            "show_trail"
        )

        self.create_checkbox(
            parent,
            "시뮬레이션 통계 표시",
            "show_statistics"
        )

        self.create_description(
            parent,
            "표시 설정은 시뮬레이션의 시각적 요소를 "
            "관리하며 신경망의 감각 능력에는 "
            "영향을 주지 않습니다."
        )


    # ==============================
    # 실행 설정
    # ==============================

    def create_execution_settings(self, parent):

        self.create_combobox(
            parent,
            "기본 실행 배속",
            "default_speed",
            (1, 2, 5, 10, 50)
        )

        self.create_checkbox(
            parent,
            "화면 없는 고속 학습 모드",
            "headless_mode"
        )

        self.create_description(
            parent,
            "고속 학습 모드는 화면을 그리지 않고 "
            "시뮬레이션 연산만 진행하는 기능입니다."
        )


    # ==============================
    # 저장 설정
    # ==============================

    def create_save_settings(self, parent):

        self.create_checkbox(
            parent,
            "자동 저장 활성화",
            "auto_save"
        )

        self.create_entry(
            parent,
            "자동 저장 주기 (세대)",
            "auto_save_interval"
        )

        self.create_entry(
            parent,
            "백업 파일 보존 개수",
            "backup_count"
        )

        tk.Label(
            parent,
            text="시뮬레이션 저장 경로",
            font=(FONT, 11),
            bg=PANEL_COLOR,
            fg=TEXT_COLOR
        ).pack(
            anchor="w",
            pady=(15, 5)
        )

        path_frame = tk.Frame(
            parent,
            bg=PANEL_COLOR
        )

        path_frame.pack(fill="x")

        tk.Entry(
            path_frame,
            textvariable=self.variables["save_directory"],
            font=(FONT, 10),
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            relief="flat"
        ).pack(
            side="left",
            fill="x",
            expand=True,
            ipady=8
        )

        self.create_button(
            path_frame,
            "찾아보기",
            self.select_directory
        ).pack(
            side="right",
            padx=(8, 0)
        )

        self.create_description(
            parent,
            "저장 경로를 변경해도 기존 학습 데이터가 "
            "자동으로 이동하지는 않습니다."
        )


    # ==============================
    # 기타 설정
    # ==============================

    def create_other_settings(self, parent):

        self.create_combobox(
            parent,
            "프로그램 언어",
            "language",
            ("ko", "en")
        )

        self.create_description(
            parent,
            "ko : 한국어\n"
            "en : English\n\n"
            "다국어 지원은 추후 연결할 예정입니다."
        )


    # ==============================
    # 저장 폴더 선택
    # ==============================

    def select_directory(self):

        directory = filedialog.askdirectory(
            parent=self.window,
            title="시뮬레이션 저장 폴더 선택"
        )

        if directory:

            self.variables["save_directory"].set(
                directory
            )


    # ==============================
    # 하단 버튼 영역
    # ==============================

    def create_bottom_buttons(self):

        frame = tk.Frame(
            self.window,
            bg=BACKGROUND_COLOR
        )

        frame.pack(
            side="bottom",
            fill="x",
            padx=25,
            pady=15
        )

        self.create_button(
            frame,
            "기본값 복원",
            self.reset_settings
        ).pack(side="left")

        self.create_button(
            frame,
            "저장",
            self.save_settings
        ).pack(
            side="right",
            padx=(8, 0)
        )

        self.create_button(
            frame,
            "취소",
            self.close
        ).pack(side="right")


    # ==============================
    # 기본 설정 복원
    # ==============================

    def reset_settings(self):

        result = messagebox.askyesno(
            "기본값 복원",
            "모든 설정을 기본값으로 복원하시겠습니까?",
            parent=self.window
        )

        if not result:

            return

        defaults = self.settings.get_defaults()

        for key, value in defaults.items():

            self.variables[key].set(value)


    # ==============================
    # 설정값 수집
    # ==============================

    def collect_settings(self):

        values = {}

        defaults = self.settings.get_defaults()

        for key, default_value in defaults.items():

            raw_value = self.variables[key].get()

            try:

                if type(default_value) is bool:

                    value = raw_value

                elif type(default_value) is int:

                    value = int(raw_value)

                elif type(default_value) is float:

                    value = float(raw_value)

                else:

                    value = str(raw_value).strip()

            except (ValueError, TypeError):

                raise ValueError(
                    f"잘못된 입력값: {key}"
                )

            if not self.settings.validate(key, value):

                raise ValueError(
                    f"허용되지 않는 설정값: {key}"
                )

            values[key] = value

        return values


    # ==============================
    # 환경 설정 저장
    # ==============================

    def save_settings(self):

        try:

            values = self.collect_settings()

            self.settings.update(values)

            self.settings.save()

        except (OSError, ValueError, KeyError) as error:

            messagebox.showerror(
                "설정 저장 오류",
                str(error),
                parent=self.window
            )

            return

        messagebox.showinfo(
            "환경 설정",
            "환경 설정이 저장되었습니다.",
            parent=self.window
        )

        self.close()


    # ==============================
    # 환경 설정 창 닫기
    # ==============================

    def close(self):

        self.window.destroy()


# ==============================
# 외부 호출 함수
# ==============================

def open_settings(parent):

    return SettingsUI(parent)