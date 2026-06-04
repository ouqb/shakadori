import streamlit as st
import random
import glob
import os

QUESTIONS_PER_QUIZ = 10

# -----------------------------
# 读取 markdown 题库
# -----------------------------
def load_questions():
    questions = []

    files = glob.glob("questions/*.md")

    for file in files:
        chapter = os.path.splitext(os.path.basename(file))[0]

        with open(file, "r", encoding="utf-8") as f:
            content = f.read()

        blocks = content.strip().split("\n\n")

        for block in blocks:
            lines = [
                line.strip()
                for line in block.split("\n")
                if line.strip()
            ]

            if not lines:
                continue

            question = ""
            correct = ""
            wrongs = []

            for line in lines:
                if line.startswith("# "):
                    question = line[2:]

                elif line.startswith("* "):
                    correct = line[2:]

                elif line.startswith("- "):
                    wrongs.append(line[2:])

            if question and correct and len(wrongs) >= 1:
                choices = [correct] + wrongs

                questions.append({
                    "chapter": chapter,
                    "question": question,
                    "correct": correct,
                    "choices": choices
                })

    return questions

# -----------------------------
# 初始化
# -----------------------------
if "quiz_started" not in st.session_state:
    st.session_state.quiz_started = False

if "quiz" not in st.session_state:
    st.session_state.quiz = []

if "current" not in st.session_state:
    st.session_state.current = 0

if "answers" not in st.session_state:
    st.session_state.answers = []

# -----------------------------
# 页面标题
# -----------------------------
st.set_page_config(page_title="社会科復習アプリ")
st.title("社会科復習アプリ")

# -----------------------------
# 首页
# -----------------------------
if not st.session_state.quiz_started:

    all_questions = load_questions()

    chapters = sorted(list(set(
        q["chapter"] for q in all_questions
    )))

    st.sidebar.header("章节选择")

    selected_chapters = []

    for chapter in chapters:
        if st.sidebar.checkbox(chapter, value=True):
            selected_chapters.append(chapter)

    if st.button("スタート"):

        filtered = [
            q for q in all_questions
            if q["chapter"] in selected_chapters
        ]

        if len(filtered) < QUESTIONS_PER_QUIZ:
            st.error(f"题目不足，需要至少 {QUESTIONS_PER_QUIZ} 题")
            st.stop()

        quiz = random.sample(filtered, QUESTIONS_PER_QUIZ)

        for q in quiz:
            random.shuffle(q["choices"])

        st.session_state.quiz = quiz
        st.session_state.current = 0
        st.session_state.answers = []
        st.session_state.quiz_started = True

        st.rerun()

# -----------------------------
# 答题页
# -----------------------------
elif st.session_state.current < QUESTIONS_PER_QUIZ:

    idx = st.session_state.current
    q = st.session_state.quiz[idx]

    st.subheader(f"第 {idx + 1} / {QUESTIONS_PER_QUIZ} 問")

    st.markdown(f"## {q['question']}")

    selected = st.radio(
        "选择答案",
        q["choices"],
        key=f"q_{idx}"
    )

    if st.button("回答"):

        is_correct = selected == q["correct"]

        st.session_state.answers.append({
            "question": q["question"],
            "selected": selected,
            "correct": q["correct"],
            "is_correct": is_correct
        })

        st.session_state.current += 1

        st.rerun()

# -----------------------------
# 总结页
# -----------------------------
else:

    answers = st.session_state.answers

    correct_count = sum(
        1 for a in answers
        if a["is_correct"]
    )

    accuracy = int(correct_count / QUESTIONS_PER_QUIZ * 100)

    st.title("結果")

    st.markdown(f"# {correct_count} / {QUESTIONS_PER_QUIZ} 正解！")

    st.markdown(f"## 正答率：{accuracy}%")

    st.divider()

    for i, a in enumerate(answers):

        if a["is_correct"]:
            st.success(
                f"⭕ Q{i+1} {a['question']}"
            )
        else:
            st.error(
                f"❌ Q{i+1} {a['question']}"
            )

        st.write(f"あなたの答え：{a['selected']}")
        st.write(f"正解：{a['correct']}")

        st.divider()

    if st.button("もう一回"):

        st.session_state.quiz_started = False
        st.session_state.quiz = []
        st.session_state.current = 0
        st.session_state.answers = []

        st.rerun()
