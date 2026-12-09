import tkinter as tk

from tkinter import ttk, messagebox

import storage
import settings_ui


# ==============================
# GUI 디자인 설정
# ==============================

WINDOW_WIDTH = 500
WINDOW_HEIGHT = 600

BACKGROUND_COLOR = "#151B24"
BUTTON_COLOR = "#26374B"
BUTTON_HOVER_COLOR = "#354C66"
TEXT_COLOR = "#FFFFFF"
SUB_TEXT_COLOR = "#9BA8B8"
ACCENT_COLOR = "#83B6FF"

FONT = "맑은 고딕"


class MainMenu:

    def __init__(self):

        self.result = None

        self.root = tk.Tk()

        self.root.title("NeuroTest")
        self.root.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        )

        self.root.resizable(False, False)

        self.root.configure(
            bg=BACKGROUND_COLOR
        )

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

        self.center_window()

        self.show_main_menu()

    # ==============================
    # 화면 중앙 배치
    # ==============================

    def center_window(self):

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        x = (screen_width - WINDOW_WIDTH) // 2
        y = (screen_height - WINDOW_HEIGHT) // 2

        self.root.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}"
        )

    # ==============================
    # 기존 화면 제거
    # ==============================

    def clear_screen(self):

        for widget in self.root.winfo_children():

            widget.destroy()

    # ==============================
    # 공통 제목 생성
    # ==============================

    def create_title(self, title, subtitle):

        tk.Label(
            self.root,
            text=title,
            font=(FONT, 28, "bold"),
            bg=BACKGROUND_COLOR,
            fg=ACCENT_COLOR
        ).pack(pady=(40, 5))

        tk.Label(
            self.root,
            text=subtitle,
            font=(FONT, 10),
            bg=BACKGROUND_COLOR,
            fg=SUB_TEXT_COLOR
        ).pack(pady=(0, 30))

    # ==============================
    # 공통 버튼 생성
    # ==============================

    def create_button(
        self,
        parent,
        text,
        command,
        enabled=True
    ):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=(FONT, 12),
            bg=BUTTON_COLOR,
            fg=TEXT_COLOR,
            activebackground=BUTTON_HOVER_COLOR,
            activeforeground=TEXT_COLOR,
            disabledforeground="#687483",
            relief="flat",
            bd=0,
            height=2,
            cursor="hand2" if enabled else "arrow",
            state=tk.NORMAL if enabled else tk.DISABLED
        )

        button.pack(
            fill="x",
            pady=6
        )

        if enabled:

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
    # 메인 메뉴
    # ==============================

    def show_main_menu(self):

        self.clear_screen()

        self.create_title(
            "NeuroTest",
            "Artificial Life & Evolution Simulator"
        )

        button_frame = tk.Frame(
            self.root,
            bg=BACKGROUND_COLOR
        )

        button_frame.pack(
            fill="x",
            padx=50
        )

        self.create_button(
            button_frame,
            "새로운 시뮬레이션",
            self.show_create_menu
        )

        self.create_button(
            button_frame,
            "저장된 시뮬레이션 불러오기",
            self.show_load_menu
        )

        self.create_button(
            button_frame,
            "개체군 경쟁 (개발 예정)",
            None,
            enabled=False
        )

        self.create_button(
            button_frame,
            "환경 설정",
            lambda: settings_ui.open_settings(self.root)
        )

        self.create_button(
            button_frame,
            "종료",
            self.close
        )

        tk.Label(
            self.root,
            text="NeuroTest v0.1 | Development",
            font=(FONT, 9),
            bg=BACKGROUND_COLOR,
            fg=SUB_TEXT_COLOR
        ).pack(
            side="bottom",
            pady=20
        )

    # ==============================
    # 새로운 시뮬레이션 생성 화면
    # ==============================

    def show_create_menu(self):

        self.clear_screen()

        self.create_title(
            "새로운 시뮬레이션",
            "새로운 개체군의 진화를 시작합니다."
        )

        content_frame = tk.Frame(
            self.root,
            bg=BACKGROUND_COLOR
        )

        content_frame.pack(
            fill="x",
            padx=50
        )

        tk.Label(
            content_frame,
            text="시뮬레이션 이름",
            font=(FONT, 11),
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        ).pack(
            anchor="w",
            pady=(10, 8)
        )

        self.name_entry = tk.Entry(
            content_frame,
            font=(FONT, 13),
            bg="#202A36",
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            relief="flat"
        )

        self.name_entry.pack(
            fill="x",
            ipady=10
        )

        self.name_entry.focus_set()

        self.name_entry.bind(
            "<Return>",
            lambda event: self.create_simulation()
        )

        tk.Label(
            content_frame,
            text="한글, 영문, 숫자, _, - 사용 가능",
            font=(FONT, 9),
            bg=BACKGROUND_COLOR,
            fg=SUB_TEXT_COLOR
        ).pack(
            anchor="w",
            pady=(8, 25)
        )

        self.create_button(
            content_frame,
            "시뮬레이션 시작",
            self.create_simulation
        )

        self.create_button(
            content_frame,
            "돌아가기",
            self.show_main_menu
        )

    # ==============================
    # 새로운 시뮬레이션 실행
    # ==============================

    def create_simulation(self):

        save_name = self.name_entry.get().strip()

        if not save_name:

            messagebox.showwarning(
                "입력 오류",
                "시뮬레이션 이름을 입력하세요.",
                parent=self.root
            )

            return

        try:

            if storage.save_exists(save_name):

                messagebox.showwarning(
                    "이름 중복",
                    "이미 존재하는 시뮬레이션입니다.",
                    parent=self.root
                )

                return

        except ValueError:

            messagebox.showerror(
                "이름 오류",
                "사용할 수 없는 이름입니다.\n"
                "한글, 영문, 숫자, _, -만 사용하세요.",
                parent=self.root
            )

            return

        # 기존 main.py와 동일한 반환 형식
        self.result = (save_name, False)

        self.root.destroy()

    # ==============================
    # 저장된 시뮬레이션 목록 화면
    # ==============================

    def show_load_menu(self):

        self.clear_screen()

        self.create_title(
            "시뮬레이션 불러오기",
            "저장된 개체군을 선택하세요."
        )

        self.saves = storage.list_saves()

        content_frame = tk.Frame(
            self.root,
            bg=BACKGROUND_COLOR
        )

        content_frame.pack(
            fill="both",
            expand=True,
            padx=25
        )

        # 저장 목록 스타일
        style = ttk.Style(self.root)

        style.theme_use("clam")

        style.configure(
            "Neuro.Treeview",
            background="#202A36",
            foreground=TEXT_COLOR,
            fieldbackground="#202A36",
            rowheight=35,
            font=(FONT, 10),
            borderwidth=0
        )

        style.configure(
            "Neuro.Treeview.Heading",
            background=BUTTON_COLOR,
            foreground=TEXT_COLOR,
            font=(FONT, 10, "bold")
        )

        style.map(
            "Neuro.Treeview",
            background=[
                ("selected", BUTTON_HOVER_COLOR)
            ],
            foreground=[
                ("selected", TEXT_COLOR)
            ]
        )

        # 목록 영역
        list_frame = tk.Frame(
            content_frame,
            bg=BACKGROUND_COLOR
        )

        list_frame.pack(
            fill="both",
            expand=True
        )

        self.save_tree = ttk.Treeview(
            list_frame,
            columns=(
                "name",
                "generation",
                "best_score"
            ),
            show="headings",
            selectmode="browse",
            style="Neuro.Treeview",
            height=6
        )

        self.save_tree.heading(
            "name",
            text="이름"
        )

        self.save_tree.heading(
            "generation",
            text="세대"
        )

        self.save_tree.heading(
            "best_score",
            text="최고 점수"
        )

        self.save_tree.column(
            "name",
            width=180,
            anchor="w"
        )

        self.save_tree.column(
            "generation",
            width=90,
            anchor="center"
        )

        self.save_tree.column(
            "best_score",
            width=110,
            anchor="center"
        )

        scrollbar = ttk.Scrollbar(
            list_frame,
            orient="vertical",
            command=self.save_tree.yview
        )

        self.save_tree.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.save_tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        # 저장 데이터 목록 추가
        for index, save in enumerate(self.saves):

            self.save_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    save["save_name"],
                    save["generation"],
                    f'{save["best_score"]:.1f}'
                )
            )

        self.save_tree.bind(
            "<Double-1>",
            lambda event: self.load_simulation()
        )

        if not self.saves:

            tk.Label(
                content_frame,
                text="저장된 시뮬레이션이 없습니다.",
                font=(FONT, 10),
                bg=BACKGROUND_COLOR,
                fg=SUB_TEXT_COLOR
            ).pack(pady=10)

        button_frame = tk.Frame(
            content_frame,
            bg=BACKGROUND_COLOR
        )

        button_frame.pack(
            fill="x",
            pady=(15, 20)
        )

        self.create_button(
            button_frame,
            "선택한 시뮬레이션 실행",
            self.load_simulation,
            enabled=bool(self.saves)
        )

        self.create_button(
            button_frame,
            "돌아가기",
            self.show_main_menu
        )

    # ==============================
    # 선택된 시뮬레이션 실행
    # ==============================

    def load_simulation(self):

        selected = self.save_tree.selection()

        if not selected:

            messagebox.showwarning(
                "선택 오류",
                "시뮬레이션을 선택하세요.",
                parent=self.root
            )

            return

        index = int(selected[0])

        save_name = self.saves[index]["save_name"]

        # 기존 main.py와 동일한 반환 형식
        self.result = (save_name, True)

        self.root.destroy()

    # ==============================
    # 프로그램 종료
    # ==============================

    def close(self):

        self.result = None

        self.root.destroy()

    # ==============================
    # GUI 실행
    # ==============================

    def run(self):

        self.root.mainloop()

        return self.result


# ==============================
# main.py 연결 함수
# ==============================

def start_menu():

    menu = MainMenu()

    return menu.run()