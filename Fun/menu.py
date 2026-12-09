import storage


# ==============================
# 새로운 시뮬레이션 생성
# ==============================

def create_simulation():

    while True:

        save_name = input(
            "새로운 시뮬레이션 이름: "
        ).strip()

        try:

            if storage.save_exists(save_name):

                print("이미 존재하는 이름입니다.")
                continue

            return save_name, False

        except ValueError:

            print("사용할 수 없는 이름입니다.")
            print("한글, 영문, 숫자, _, - 사용 가능")


# ==============================
# 저장된 시뮬레이션 선택
# ==============================

def select_simulation():

    saves = storage.list_saves()

    if not saves:

        print("저장된 시뮬레이션이 없습니다.")
        return None

    print("\n===== 저장된 시뮬레이션 =====")

    for index, save in enumerate(saves, start=1):

        print(
            f"{index}. {save['save_name']} "
            f"| 세대: {save['generation']} "
            f"| 최고 점수: {save['best_score']:.1f}"
        )

    print("0. 돌아가기")

    while True:

        choice = input("선택: ").strip()

        if choice == "0":
            return None

        if choice.isdigit():

            index = int(choice) - 1

            if 0 <= index < len(saves):

                return saves[index]["save_name"], True

        print("올바른 번호를 입력하세요.")


# ==============================
# 시작 메뉴
# ==============================

def start_menu():

    while True:

        print("\n==============================")
        print("          NeuroTest")
        print("==============================")
        print("1. 새로운 시뮬레이션")
        print("2. 저장된 시뮬레이션 불러오기")
        print("0. 종료")
        print("==============================")

        choice = input("선택: ").strip()

        if choice == "1":

            return create_simulation()

        elif choice == "2":

            result = select_simulation()

            if result is not None:
                return result

        elif choice == "0":

            return None

        else:

            print("올바른 번호를 입력하세요.")