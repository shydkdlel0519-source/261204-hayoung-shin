import math
import random
import re

import streamlit as st


st.set_page_config(page_title="규칙 탐험대", page_icon="🔎", layout="wide")

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 12% 9%, rgba(255, 210, 94, 0.20) 0 7rem, transparent 7.1rem),
            radial-gradient(circle at 88% 28%, rgba(107, 197, 231, 0.17) 0 9rem, transparent 9.1rem),
            linear-gradient(135deg, #fff8df 0%, #e8f7ed 48%, #e8f1ff 100%);
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #e1f4ff 0%, #f5eaff 100%);
    }
    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    h1 { font-size: 2.8rem !important; color: #23395d; }
    h2 { font-size: 2.2rem !important; color: #315b77; }
    h3 { font-size: 1.8rem !important; }
    p, label, [data-testid="stCaptionContainer"] {
        font-size: 1.3rem !important;
        line-height: 1.6 !important;
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        font-size: 1.3rem !important;
    }
    .stButton > button {
        min-height: 3.2rem;
        padding: 0.55rem 1rem;
        border-radius: 0.8rem;
        font-size: 1.3rem;
        font-weight: 700;
    }
    .stButton > button:hover {
        border-color: #ff9f43;
        color: #23395d;
        transform: translateY(-1px);
    }
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] {
        font-size: 1.3rem !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-width: 2px !important;
        border-color: #8eb3c7 !important;
        border-radius: 0.65rem !important;
        background: rgba(255, 255, 255, 0.82);
        min-height: 3.5rem;
    }
    .st-key-math_table [data-testid="stHorizontalBlock"],
    .st-key-time_table [data-testid="stHorizontalBlock"] {
        gap: 0 !important;
    }
    .st-key-math_table [data-testid="stVerticalBlock"],
    .st-key-time_table [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }
    .st-key-math_table [data-testid="column"],
    .st-key-time_table [data-testid="column"] {
        padding: 0 !important;
    }
    .st-key-math_table [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-time_table [data-testid="stVerticalBlockBorderWrapper"] {
        border-width: 1px !important;
        border-radius: 0 !important;
    }
    .st-key-math_table {
        max-width: 900px;
        margin: 0 auto;
    }
    .st-key-time_table {
        max-width: 540px;
        margin: 0 auto;
    }
    .st-key-math_table [data-testid="stVerticalBlockBorderWrapper"] {
        aspect-ratio: 1 / 1;
        min-height: 0;
        height: auto;
        padding: 0.2rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .st-key-math_table p {
        text-align: center;
        font-size: 1.6rem !important;
    }
    .st-key-math_table [data-testid="stTextInput"] input {
        text-align: center;
    }
    .st-key-time_table p {
        text-align: center;
        font-size: 1.4rem !important;
    }
    .explorer-banner {
        margin: 0.5rem 0 1.5rem;
        padding: 1.25rem 1.5rem;
        border: 2px solid #78a9c2;
        border-radius: 1rem;
        background: linear-gradient(110deg, #dff4ff, #fff1c9 55%, #e5f7df);
        color: #23395d;
        font-size: 1.55rem;
        font-weight: 800;
        text-align: center;
        box-shadow: 0 0.35rem 1rem rgba(35, 57, 93, 0.1);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

THEMES = {
    "표 채우기": "➕",
    "색칠하기": "🎨",
    "그림 고르기": "🖼️",
    "출발 시각표": "🚌",
}
PAGES = ["처음 화면", *THEMES, "나만의 규칙 만들기"]
PALETTE = [
    ("빨강", "🟥"),
    ("파랑", "🟦"),
    ("노랑", "🟨"),
    ("초록", "🟩"),
]
PALETTE_HEX = ["#ef5350", "#42a5f5", "#ffca28", "#66bb6a"]
SHAPE_SPECS = {
    "square": ("사각형", '<rect x="17" y="17" width="66" height="66"/>'),
    "triangle": ("삼각형", '<polygon points="50,10 91,86 9,86"/>'),
    "circle": ("원", '<circle cx="50" cy="50" r="40"/>'),
    "diamond": ("마름모", '<polygon points="50,7 91,50 50,93 9,50"/>'),
}
VEHICLE_ICONS = {"배": "⛴️", "버스": "🚌", "기차": "🚆"}


def make_inscribed_polygon_motif(sides, name):
    vertices = []
    for index in range(sides):
        angle = -math.pi / 2 + 2 * math.pi * index / sides
        vertices.append((50 + 44 * math.cos(angle), 50 + 44 * math.sin(angle)))

    regions = []
    for index, (x1, y1) in enumerate(vertices):
        x2, y2 = vertices[(index + 1) % sides]
        regions.extend(
            [
                f"M{x1:.1f} {y1:.1f} A44 44 0 0 1 {x2:.1f} {y2:.1f} Z",
                f"M50 50 L{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f} Z",
            ]
        )

    points = " ".join(f"{x:.1f},{y:.1f}" for x, y in vertices)
    return {
        "name": name,
        "regions": regions,
        "outline": (
            '<circle cx="50" cy="50" r="44" fill="none"/>'
            f'<polygon points="{points}" fill="none"/>'
        ),
    }


SQUARE_DIAGONAL_MOTIF = {
    "name": "대각선 사각형",
    "regions": [
        "M10 10 L50 50 L10 90 Z",
        "M90 10 L50 50 L10 10 Z",
        "M90 90 L50 50 L90 10 Z",
        "M10 90 L50 50 L90 90 Z",
    ],
    "outline": '<rect x="10" y="10" width="80" height="80" fill="none"/>',
}

TRIANGLE_SQUARE_MOTIF = {
    "name": "삼각형 안의 사각형",
    "regions": [
        "M50 5 L68 42 L32 42 Z",
        "M32 42 L68 42 L50 60 Z",
        "M68 42 L50 5 L95 90 L68 78 Z",
        "M68 42 L68 78 L50 60 Z",
        "M32 78 L68 78 L95 90 L5 90 Z",
        "M68 78 L32 78 L50 60 Z",
        "M32 78 L32 42 L50 5 L5 90 Z",
        "M32 42 L50 60 L32 78 Z",
    ],
    "outline": (
        '<polygon points="50,5 95,90 5,90" fill="none"/>'
        '<rect x="32" y="42" width="36" height="36" fill="none"/>'
    ),
}

COLOR_MOTIFS = [
    make_inscribed_polygon_motif(4, "원에 내접한 사각형과 대각선"),
    make_inscribed_polygon_motif(3, "원에 내접한 삼각형"),
    TRIANGLE_SQUARE_MOTIF,
]


def new_id():
    return random.randrange(1_000_000_000)


def difficulty_level(kind):
    return min(st.session_state.get(f"streak_{kind}", 0) // 2, 4)


def make_table_question(level=0):
    operation = random.choice(["+", "−", "×"])
    size = 3 if level < 2 else 4

    if operation == "+":
        rows = random.sample(range(1, 10), size)
        columns = random.sample(range(1, 10), size)
    elif operation == "−":
        rows = sorted(random.sample(range(4, 10), size))
        columns = sorted(random.sample(range(1, 5), size))
    else:
        rows = random.sample(range(1, 10), size)
        columns = random.sample(range(1, 10), size)

    answers = []
    for row in rows:
        line = []
        for column in columns:
            if operation == "+":
                line.append(row + column)
            elif operation == "−":
                line.append(row - column)
            else:
                line.append(row * column)
        answers.append(line)

    blank_count = min(1 + level, size * size)
    blanks = set(
        random.sample(
            [(row, column) for row in range(size) for column in range(size)],
            blank_count,
        )
    )
    return {
        "id": new_id(),
        "operation": operation,
        "rows": rows,
        "columns": columns,
        "answers": answers,
        "blanks": blanks,
    }


def make_color_question(level=0):
    if level < 2:
        motif = SQUARE_DIAGONAL_MOTIF
    elif level < 4:
        motif = random.choice(COLOR_MOTIFS[:2])
    else:
        motif = random.choice(COLOR_MOTIFS)
    region_count = len(motif["regions"])
    step_options = [1, -1]
    if level >= 3 and region_count >= 6:
        step_options.extend([2, -2])
    step = random.choice(step_options)
    start = random.randrange(region_count)
    color_count = 2 if level >= 2 else 1
    color_start = random.randrange(color_count)
    sequence = [
        {
            "sector": (start + step * position) % region_count,
            "color": (color_start + position) % color_count,
        }
        for position in range(5 + level)
    ]
    return {
        "id": new_id(),
        "motif": motif,
        "sequence": sequence,
        "blank": 2,
        "answer": sequence[2]["sector"],
        "choice": None,
    }


def make_shape_question(level=0):
    shape_count = min(2 + level // 2, len(SHAPE_SPECS))
    shape_pattern = random.sample(list(SHAPE_SPECS), shape_count)
    color_pattern = random.sample(range(4), shape_count)
    sequence = [
        {
            "shape": shape_pattern[position % shape_count],
            "color": color_pattern[position % shape_count],
        }
        for position in range(5 + level)
    ]
    blank = 2
    answer = sequence[blank]
    choices = [
        {"shape": shape, "color": color}
        for shape in shape_pattern
        for color in color_pattern
    ]
    distractors = [choice for choice in choices if choice != answer]
    options = [answer, *random.sample(distractors, min(3, len(distractors)))]
    random.shuffle(options)
    return {
        "id": new_id(),
        "sequence": sequence,
        "blank": blank,
        "answer": answer,
        "options": options,
        "choice": None,
    }


def make_timetable_question(level=0):
    vehicles = [
        ("배", "성산항", "우도"),
        ("버스", "제주시", "서귀포"),
        ("기차", "봄마을역", "바다역"),
        ("버스", "학교 앞", "박물관"),
    ]
    vehicle, departure, destination = random.choice(vehicles)
    step = [10, 10, 20, 20, 30][level]
    start = random.randint(8, 10) * 60
    times = [start + step * i for i in range(4 + level)]
    blank = 2
    return {
        "id": new_id(),
        "vehicle": vehicle,
        "departure": departure,
        "destination": destination,
        "step": step,
        "times": times,
        "blank": blank,
    }


QUESTION_MAKERS = {
    "table": make_table_question,
    "color": make_color_question,
    "timetable": make_timetable_question,
}


def question_signature(kind, question):
    if kind == "table":
        return (
            question["operation"],
            tuple(question["rows"]),
            tuple(question["columns"]),
            tuple(sorted(question["blanks"])),
        )
    if kind == "color":
        return (
            question["motif"]["name"],
            tuple((step["sector"], step["color"]) for step in question["sequence"]),
        )
    if kind == "shape":
        return (
            tuple(
                (item["shape"], item["color"]) for item in question["sequence"]
            ),
            question["blank"],
        )
    return (
        question["vehicle"],
        question["departure"],
        question["destination"],
        tuple(question["times"]),
        question["blank"],
    )


def make_unique_question(kind, level):
    previous = st.session_state.get(f"previous_question_{kind}")
    for _ in range(100):
        if kind == "shape":
            question = make_shape_question(level)
        else:
            question = QUESTION_MAKERS[kind](level)
        if question_signature(kind, question) != previous:
            return question
    raise RuntimeError(f"Unable to create a different {kind} question after 100 attempts")


def question_uses_current_schema(kind, question):
    if not isinstance(question, dict):
        return False
    if kind == "color":
        motif = question.get("motif")
        sequence = question.get("sequence")
        return (
            isinstance(motif, dict)
            and isinstance(motif.get("regions"), list)
            and isinstance(sequence, list)
            and all(
                isinstance(step, dict)
                and "sector" in step
                and "color" in step
                for step in sequence
            )
        )
    if kind == "shape":
        sequence = question.get("sequence")
        return (
            isinstance(sequence, list)
            and all(
                isinstance(item, dict)
                and item.get("shape") in SHAPE_SPECS
                and item.get("color") in range(len(PALETTE_HEX))
                for item in sequence
            )
        )
    return True


def ensure_question(kind):
    key = f"question_{kind}"
    if key in st.session_state and not question_uses_current_schema(
        kind, st.session_state[key]
    ):
        st.session_state.pop(key, None)
        st.session_state.pop(f"feedback_{kind}", None)
    if key not in st.session_state:
        st.session_state[key] = make_unique_question(
            kind, difficulty_level(kind)
        )
    return st.session_state[key]


def advance_question(kind):
    question = st.session_state[f"question_{kind}"]
    st.session_state[f"previous_question_{kind}"] = question_signature(
        kind, question
    )
    st.session_state.pop(f"question_{kind}", None)
    st.session_state.pop(f"feedback_{kind}", None)


def retry_question(kind):
    question = st.session_state.get(f"question_{kind}", {})
    st.session_state.pop(f"feedback_{kind}", None)
    question.pop("streak_result", None)
    for key in question.get("answer_keys", []):
        st.session_state.pop(key, None)


def record_answer(kind, correct):
    question = st.session_state[f"question_{kind}"]
    if question.get("streak_result") is True or question.get("streak_result") == correct:
        return
    streak_key = f"streak_{kind}"
    if correct:
        st.session_state[streak_key] = st.session_state.get(streak_key, 0) + 1
    else:
        st.session_state[streak_key] = 0
    question["streak_result"] = correct


def answer_key(kind, question, suffix):
    key = f"answer_{kind}_{question['id']}_{suffix}"
    keys = question.setdefault("answer_keys", [])
    if key not in keys:
        keys.append(key)
    return key


def time_text(minutes):
    hour, minute = divmod(minutes, 60)
    return f"{hour}시" if minute == 0 else f"{hour}시 {minute}분"


def parse_time(value):
    cleaned = value.strip().replace(" ", "")
    match = re.fullmatch(r"(\d{1,2})(?::|시)(\d{1,2})?분?", cleaned)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    if hour > 23 or minute > 59:
        return None
    return hour * 60 + minute


def show_feedback(kind, hint):
    result = st.session_state.get(f"feedback_{kind}")
    if result == "correct":
        st.success("정답이에요! 규칙을 멋지게 찾았어요! 🎉")
        streak = st.session_state.get(f"streak_{kind}", 0)
        st.caption(
            f"연속 정답 {streak}회예요. 두 문제를 연속으로 맞히면 "
            "다음 문제가 조금 더 어려워져요."
        )
        st.button(
            "다음 문제",
            key=f"next_{kind}_{st.session_state[f'question_{kind}']['id']}",
            on_click=advance_question,
            args=(kind,),
            type="primary",
        )
    elif result == "wrong":
        st.warning("아쉬워요. 힌트를 보고 다시 도전해 봐요!")
        st.info(f"힌트: {hint}")
        st.button(
            "다시 도전하기",
            key=f"retry_{kind}_{st.session_state[f'question_{kind}']['id']}",
            on_click=retry_question,
            args=(kind,),
        )


def show_home():
    st.title("🔎 규칙 탐험대에 온 걸 환영해요!")
    st.markdown(
        "<div class='explorer-banner'>🧭 오늘의 탐험 미션을 골라 "
        "숨어 있는 규칙을 찾아봐요!</div>",
        unsafe_allow_html=True,
    )
    st.write("수와 모양, 시간 속에 숨어 있는 규칙을 찾아볼까요?")
    st.subheader("어떤 규칙을 찾아볼까요?")
    columns = st.columns(2)
    descriptions = {
        "표 채우기": "덧셈표, 뺄셈표, 곱셈표의 빈칸을 채워요.",
        "색칠하기": "도형 안에서 색칠되는 칸의 순서를 찾아요.",
        "그림 고르기": "도형의 모양과 색깔 규칙을 찾아요.",
        "출발 시각표": "일정한 시간 간격으로 출발하는 교통수단의 시각을 맞혀요.",
    }
    for index, (theme, emoji) in enumerate(THEMES.items()):
        with columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"### {emoji} {theme}")
                st.write(descriptions[theme])
    st.info("왼쪽 메뉴에서 풀고 싶은 활동을 골라 시작해 보세요!")


def show_table():
    kind = "table"
    question = ensure_question(kind)
    size = len(question["rows"])
    operation = question["operation"]
    st.title("➕ 표 채우기")
    st.write("계산 규칙을 고르고, 표의 빈칸을 채워 보세요!")

    with st.container(key="math_table"):
        for row_index in range(size + 1):
            cells = st.columns(size + 1, gap=None)
            if row_index == 0:
                with cells[0].container(border=True):
                    cells[0].markdown("**?**")
                for column_index, value in enumerate(question["columns"], start=1):
                    with cells[column_index].container(border=True):
                        cells[column_index].markdown(f"**{value}**")
                continue

            with cells[0].container(border=True):
                cells[0].markdown(f"**{question['rows'][row_index - 1]}**")
            for column_index in range(size):
                position = (row_index - 1, column_index)
                if position in question["blanks"]:
                    key = answer_key(kind, question, f"{position[0]}_{position[1]}")
                    with cells[column_index + 1].container(border=True):
                        cells[column_index + 1].text_input(
                            "빈칸",
                            key=key,
                            label_visibility="collapsed",
                            placeholder="?",
                        )
                else:
                    with cells[column_index + 1].container(border=True):
                        cells[column_index + 1].markdown(
                            f"**{question['answers'][row_index - 1][column_index]}**"
                        )

    operation_labels = {"+": "더하기 (+)", "−": "빼기 (−)", "×": "곱하기 (×)"}
    selected_operation = st.radio(
        "계산 규칙을 골라요.",
        list(operation_labels),
        format_func=operation_labels.__getitem__,
        index=None,
        horizontal=True,
        key=answer_key(kind, question, "operation"),
    )

    if st.button(
        "정답 확인",
        key=f"check_{kind}_{question['id']}",
        type="primary",
        disabled=st.session_state.get(f"feedback_{kind}") == "correct",
    ):
        correct = selected_operation == operation
        for row, column in question["blanks"]:
            key = answer_key(kind, question, f"{row}_{column}")
            value = st.session_state.get(key, "").strip()
            if not value.isdigit() or int(value) != question["answers"][row][column]:
                correct = False
        record_answer(kind, correct)
        st.session_state[f"feedback_{kind}"] = "correct" if correct else "wrong"
        if correct:
            st.balloons()
    show_feedback(kind, "각 칸의 왼쪽 수와 위쪽 수를 기호에 맞게 계산해요.")


def draw_color_shape(motif, sector=None, fill_color=None, size=100):
    regions = "".join(
        (
            f'<path d="{path}" fill="{"#ffffff" if index != sector else fill_color}" '
            'stroke="#333333" stroke-width="2"/>'
        )
        for index, path in enumerate(motif["regions"])
    )
    outline = (
        f'<g stroke="#333333" stroke-width="2" stroke-linejoin="round">'
        f'{motif["outline"]}</g>'
    )
    return (
        f'<svg viewBox="0 0 100 100" width="{size}" height="{size}" '
        f'xmlns="http://www.w3.org/2000/svg">{regions}{outline}</svg>'
    )


def draw_shape_icon(shape, color, size=112, missing=False):
    if missing:
        content = (
            '<circle cx="50" cy="50" r="42" fill="#ffffff" '
            'stroke="#667788" stroke-width="4" stroke-dasharray="8 6"/>'
            '<text x="50" y="62" text-anchor="middle" font-size="42" '
            'font-weight="700" fill="#667788">?</text>'
        )
    else:
        content = (
            f'<g fill="{color}" stroke="#26384a" stroke-width="4" '
            f'stroke-linejoin="round">{SHAPE_SPECS[shape][1]}</g>'
        )
    return (
        f'<svg viewBox="0 0 100 100" width="{size}" height="{size}" '
        f'xmlns="http://www.w3.org/2000/svg">{content}</svg>'
    )


def select_color_sector(kind, question_id, sector):
    question = st.session_state[f"question_{kind}"]
    if question["id"] == question_id:
        question["choice"] = sector


def select_shape_option(kind, question_id, option_index):
    question = st.session_state[f"question_{kind}"]
    if question["id"] == question_id:
        question["choice"] = question["options"][option_index]


def show_coloring():
    kind = "color"
    question = ensure_question(kind)
    st.title("🎨 규칙대로 색칠하기")
    st.write(
        f"{question['motif']['name']}에서 색칠되는 칸의 규칙을 찾아 "
        "세 번째 빈 도형에 들어갈 칸을 골라요."
    )
    cells = st.columns(len(question["sequence"]))
    for position, step in enumerate(question["sequence"]):
        cells[position].markdown(
            draw_color_shape(
                question["motif"],
                None if position == question["blank"] else step["sector"],
                PALETTE_HEX[step["color"]],
                size=112,
            ),
            unsafe_allow_html=True,
        )
        cells[position].caption(
            "물음표" if position == question["blank"] else f"{position + 1}번째"
        )

    st.subheader("보기에서 알맞은 칸을 골라요.")
    region_count = len(question["motif"]["regions"])
    for first_sector in range(0, region_count, 4):
        options = st.columns(min(4, region_count - first_sector))
        for offset, column in enumerate(options):
            sector = first_sector + offset
            with column:
                column.markdown(
                    f"<div style='text-align:center;font-size:1.4rem;font-weight:700'>"
                    f"{sector + 1}.</div>",
                    unsafe_allow_html=True,
                )
                column.markdown(
                    draw_color_shape(
                        question["motif"],
                        sector,
                        PALETTE_HEX[question["sequence"][question["blank"]]["color"]],
                        size=112,
                    ),
                    unsafe_allow_html=True,
                )
                st.button(
                    f"{sector + 1}번 선지 선택",
                    key=f"color_choice_{question['id']}_{sector}",
                    on_click=select_color_sector,
                    args=(kind, question["id"], sector),
                    use_container_width=True,
                )
                if question["choice"] == sector:
                    column.caption("선택했어요")

    if st.button(
        "정답 확인",
        key=f"check_{kind}_{question['id']}",
        type="primary",
        disabled=st.session_state.get(f"feedback_{kind}") == "correct",
    ):
        correct = question["choice"] == question["answer"]
        record_answer(kind, correct)
        st.session_state[f"feedback_{kind}"] = "correct" if correct else "wrong"
        if correct:
            st.balloons()
    show_feedback(kind, "색칠된 칸이 어느 방향으로, 몇 칸씩 움직이는지 살펴보세요.")


def show_shapes():
    kind = "shape"
    question = ensure_question(kind)

    st.title("🔷 도형과 색깔 고르기")
    st.write("도형의 모양과 색깔이 어떤 순서로 바뀌는지 살펴보세요.")
    cells = st.columns(len(question["sequence"]))
    for position, item in enumerate(question["sequence"]):
        cells[position].markdown(
            draw_shape_icon(
                item["shape"],
                PALETTE_HEX[item["color"]],
                size=96,
                missing=position == question["blank"],
            ),
            unsafe_allow_html=True,
        )
        cells[position].caption(
            "물음표" if position == question["blank"] else f"{position + 1}번째"
        )

    st.subheader("빈칸에 들어갈 도형과 색을 고르세요.")
    for first_option in range(0, len(question["options"]), 4):
        options = st.columns(min(4, len(question["options"]) - first_option))
        for offset, column in enumerate(options):
            option_index = first_option + offset
            option = question["options"][option_index]
            shape_label = SHAPE_SPECS[option["shape"]][0]
            color_label = PALETTE[option["color"]][0]
            with column:
                with column.container(border=True):
                    column.markdown(
                        f"<div style='text-align:center;font-size:1.2rem;"
                        f"font-weight:700'>{color_label} {shape_label}</div>",
                        unsafe_allow_html=True,
                    )
                    column.markdown(
                        draw_shape_icon(
                            option["shape"],
                            PALETTE_HEX[option["color"]],
                        ),
                        unsafe_allow_html=True,
                    )
                    st.button(
                        "선택",
                        key=f"shape_choice_{question['id']}_{option_index}",
                        on_click=select_shape_option,
                        args=(kind, question["id"], option_index),
                        use_container_width=True,
                    )
                    if question["choice"] == option:
                        column.caption("선택했어요")

    if st.button(
        "정답 확인",
        key=f"check_{kind}_{question['id']}",
        type="primary",
        disabled=st.session_state.get(f"feedback_{kind}") == "correct",
    ):
        correct = question["choice"] == question["answer"]
        record_answer(kind, correct)
        st.session_state[f"feedback_{kind}"] = "correct" if correct else "wrong"
        if correct:
            st.balloons()
    show_feedback(kind, "도형 모양과 색깔이 함께 반복되는 순서를 살펴보세요.")


def show_timetable():
    kind = "timetable"
    question = ensure_question(kind)
    st.title("🚌 출발 시각표 규칙 찾기")
    st.markdown(
        f"<div style='text-align:center;font-size:5rem;line-height:1.2'>"
        f"{VEHICLE_ICONS[question['vehicle']]}</div>"
        f"<div style='text-align:center;font-size:1.8rem;font-weight:700'>"
        f"{question['vehicle']}</div>",
        unsafe_allow_html=True,
    )
    st.write(
        f"**{question['departure']}**에서 **{question['destination']}**으로 가요."
    )
    st.write("출발 시각을 위에서 아래로 살펴보고 빈칸을 채워요.")
    with st.container(key="time_table"):
        with st.container(border=True):
            st.markdown("**출발 시각**")
        for position, minutes in enumerate(question["times"]):
            label = "❔" if position == question["blank"] else time_text(minutes)
            cell = st.columns(1, gap=None)[0]
            with cell.container(border=True):
                if position == question["blank"]:
                    cell.text_input(
                        "빈칸에 들어갈 출발 시각",
                        key=answer_key(kind, question, "time"),
                        placeholder="예: 9시 20분",
                        label_visibility="collapsed",
                    )
                else:
                    cell.markdown(f"**{label}**")
    st.caption("시각은 10분 단위예요. 예: 9:20 또는 9시 20분")
    key = answer_key(kind, question, "time")

    if st.button(
        "정답 확인",
        key=f"check_{kind}_{question['id']}",
        type="primary",
        disabled=st.session_state.get(f"feedback_{kind}") == "correct",
    ):
        value = parse_time(st.session_state.get(key, ""))
        correct = value == question["times"][question["blank"]]
        record_answer(kind, correct)
        st.session_state[f"feedback_{kind}"] = "correct" if correct else "wrong"
        if correct:
            st.balloons()
    show_feedback(
        kind,
        f"앞 시각에서 {question['step']}분씩 더해 보세요.",
    )


CREATOR_OUTLINES = {
    "표 채우기": (
        "규칙 예시: 2씩 커지는 덧셈표",
        "문제 예시: 표에서 빈칸의 수를 찾아보세요.",
        "힌트 예시: 각 줄에서 왼쪽 수와 위쪽 수를 더해요.",
    ),
    "색칠하기": (
        "규칙 예시: 빨강, 파랑, 노랑이 반복돼요.",
        "문제 예시: 빈칸에 들어갈 색을 찾아보세요.",
        "힌트 예시: 색깔이 어떤 순서로 반복되는지 살펴봐요.",
    ),
    "그림 고르기": (
        "규칙 예시: 빨간 사각형, 파란 삼각형이 번갈아 나와요.",
        "문제 예시: 빈칸에 들어갈 도형과 색을 골라보세요.",
        "힌트 예시: 도형 모양과 색깔이 어떻게 바뀌는지 살펴봐요.",
    ),
    "출발 시각표": (
        "규칙 예시: 10분마다 버스가 출발해요.",
        "문제 예시: 빈칸에 들어갈 출발 시각은 몇 시일까요?",
        "힌트 예시: 바로 앞 시각에서 일정한 시간을 더해요.",
    ),
}


def show_creator():
    st.title("✏️ 나만의 규칙 문제 만들기")
    st.write("테마를 고르고 규칙과 문제를 직접 만들어 친구와 나눠 보세요.")
    theme = st.selectbox("문제 테마", list(CREATOR_OUTLINES))
    rule_outline, question_outline, hint_outline = CREATOR_OUTLINES[theme]
    with st.form("create_rule_form"):
        title = st.text_input("문제 제목", placeholder="예: 신나는 색깔 기차")
        rule = st.text_area(
            "내가 만든 규칙",
            value=rule_outline,
            height=90,
            key=f"creator_rule_{theme}",
        )
        problem = st.text_area(
            "친구에게 낼 문제",
            value=question_outline,
            height=90,
            key=f"creator_problem_{theme}",
        )
        answer = st.text_input("정답")
        hint = st.text_area(
            "친구를 위한 힌트",
            value=hint_outline,
            height=70,
            key=f"creator_hint_{theme}",
        )
        submitted = st.form_submit_button("문제 만들기", type="primary")

    if submitted:
        if not title.strip() or not rule.strip() or not problem.strip() or not answer.strip():
            st.warning("제목, 규칙, 문제, 정답을 빠짐없이 적어 주세요.")
        else:
            st.session_state["created_rule"] = {
                "theme": theme,
                "title": title.strip(),
                "rule": rule.strip(),
                "problem": problem.strip(),
                "answer": answer.strip(),
                "hint": hint.strip() or "규칙을 다시 한번 살펴보세요.",
            }

    created = st.session_state.get("created_rule")
    if created:
        share_text = (
            f"🔎 나만의 규칙 문제: {created['title']}\n"
            f"테마: {created['theme']}\n"
            f"규칙: {created['rule']}\n"
            f"문제: {created['problem']}\n"
            f"힌트: {created['hint']}\n"
            f"정답: {created['answer']}"
        )
        st.subheader("친구와 나눠 보세요!")
        st.caption("아래 내용을 복사하거나 파일로 내려받아 친구에게 보내면 돼요.")
        st.code(share_text)
        st.download_button(
            "내 문제 내려받기",
            data=share_text,
            file_name="my-rule-question.txt",
            mime="text/plain",
        )


st.sidebar.title("🔎 규칙 탐험대")
page = st.sidebar.selectbox("활동 고르기", PAGES, key="selected_page")

if page == "처음 화면":
    show_home()
elif page == "표 채우기":
    show_table()
elif page == "색칠하기":
    show_coloring()
elif page == "그림 고르기":
    show_shapes()
elif page == "출발 시각표":
    show_timetable()
else:
    show_creator()
