import html
import random
import sqlite3

import pandas as pd
import streamlit as st

import art
import auth
import engine
from content_cards import CARDS
from content_python import LEVELS as PYTHON
from content_sql import SQL, SQLITE

TRACKS = {"Python": PYTHON, "SQL": SQL, "SQLite": SQLITE}
ICONS = {"Python": "🐍", "SQL": "🗃️", "SQLite": "🪶"}
WORLDS = ["🌸 Blossom Meadow (Beginner)", "🪷 Lotus River (Intermediate)", "🏰 Twilight Castle (Professional)"]
XP = [10, 20, 30]

st.set_page_config(page_title="Code Garden", page_icon="🌷", layout="centered")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@500;700;900&display=swap');
.stApp {background:linear-gradient(165deg,#ffe3f0,#fff5fa 45%,#f3e8ff);}
.stApp, h1,h2,h3,p,label,li {font-family:'Nunito',sans-serif; color:#55213f;}
h1,h2,h3 {color:#b8306b !important;}
.card {background:#fff;border:3px solid #ffb3d1;border-radius:22px;padding:14px 18px;margin:9px 0;
       box-shadow:0 5px 0 #ffd3e5;color:#55213f;white-space:pre-wrap;}
.hint {border-color:#ffcc66;box-shadow:0 5px 0 #ffe8b3;animation:pop .4s ease-out;}
.boxes {display:flex;gap:10px;flex-wrap:wrap;}
.box {background:#fff;border:3px dashed #d58cff;border-radius:16px;padding:8px 14px;color:#55213f;
      overflow-wrap:anywhere;animation:pop .4s ease-out;}
.stButton button,.stFormSubmitButton button {border-radius:999px;background:#c93676;border:none;font-weight:700;}
.stButton button p,.stFormSubmitButton button p {color:#fff;}
.stButton button:disabled {background:#e9cbd9;}
.stButton button:disabled p {color:#6e5060;}
textarea {font-family:Consolas,monospace !important;}
@keyframes pop {from{transform:scale(.75);opacity:0}to{transform:scale(1);opacity:1}}
@media (prefers-reduced-motion:reduce){.hint,.box{animation:none}}
</style>""", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("page", "home")


def card(text, extra=""):
    safe = html.escape(text)
    st.markdown(f'<div class="card {extra}">{safe.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)


def picture(theme, progress):
    st.markdown(art.as_img(art.scene(theme, progress)), unsafe_allow_html=True)


def go(page, track=None, number=None):
    ss.page = page
    if track is not None:
        ss.track = track
    if number is not None:
        ss.number = number


def sign_out():
    ss.clear()


def key_of(track, i):
    return f"{track}:{i}"


def show_table(columns, rows):
    # Number repeated column names so the table can be drawn.
    names = [c if columns.index(c) == n else f"{c} ({n+1})" for n, c in enumerate(columns)]
    st.dataframe(pd.DataFrame(rows, columns=names), hide_index=True)


def login_page():
    st.title("🌷 Code Garden")
    picture(0, .5)
    card("Learn Python, SQL and SQLite one tiny step at a time. 💗")
    enter, join = st.tabs(["Log in", "Create account"])
    with enter:
        with st.form("login"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Enter my garden"):
                user, message = auth.log_in(email, password)
                if user:
                    ss.user = user
                    st.rerun()
                st.error(message)
    with join:
        with st.form("signup", clear_on_submit=False):
            name = st.text_input("Nickname")
            email = st.text_input("Email", key="new-email")
            password = st.text_input("New password (8 or more characters)", type="password")
            again = st.text_input("Type the password again", type="password")
            st.caption("Saved only on this computer. Children: ask a parent or guardian first. "
                       "There is no password reset yet, so remember your password.")
            if st.form_submit_button("Create my garden"):
                message = "The passwords do not match." if password != again else auth.sign_up(name, email, password)
                if message:
                    st.error(message)
                else:
                    st.success("Your garden is ready. Now open the Log in tab.")


def home_page(done):
    st.title(f"🌷 Hello, {ss.user['name']}!".replace("*", "").replace("[", "("))
    total = sum(len(v) for v in TRACKS.values())
    picture(0, len(done) / total)
    xp = sum(XP[levels[i]["world"]] for t, levels in TRACKS.items()
             for i in range(len(levels)) if key_of(t, i) in done)
    a, b, c = st.columns(3)
    a.metric("⭐ XP", xp)
    b.metric("🌼 Levels done", f"{len(done)}/{total}")
    c.metric("💎 Garden rank", 1 + xp // 100)
    st.subheader("Choose your adventure")
    for column, (track, levels) in zip(st.columns(3), TRACKS.items()):
        with column:
            count = sum(key_of(track, i) in done for i in range(len(levels)))
            st.progress(count / len(levels), text=f"{count}/{len(levels)}")
            st.button(f"{ICONS[track]} {track}", on_click=go, args=("map", track), key=f"home-{track}")
    st.caption("New to databases? Start SQL levels 1 to 6, then try SQLite.")
    st.button("🃏 Flashcard Garden", on_click=go, args=("cards",))


def map_page(done):
    track = ss.track
    levels = TRACKS[track]
    st.title(f"{ICONS[track]} {track} Adventure Map")
    st.button("🏡 Home", on_click=go, args=("home",))
    for world in range(3):
        items = [i for i, lv in enumerate(levels) if lv["world"] == world]
        if not items:
            continue
        st.subheader(WORLDS[world])
        picture(world, sum(key_of(track, i) in done for i in items) / len(items))
        columns = st.columns(2)
        for n, i in enumerate(items):
            finished = key_of(track, i) in done
            open_now = finished or i == 0 or key_of(track, i - 1) in done
            mark = "🌸" if finished else ("🌱" if open_now else "🔒")
            columns[n % 2].button(f"{mark} {i+1}. {levels[i]['title']}", key=f"map-{track}-{i}",
                                  disabled=not open_now, on_click=go, args=("level", track, i))


def finish(key):
    auth.save_level(ss.user["email"], key)
    ss[f"party-{key}"] = True


def quiz_box(level, key, done):
    options = list(level["options"])
    random.Random(key).shuffle(options)
    pick = st.radio(level["quiz"], options, index=None, key=f"quiz-{key}")
    if pick is None:
        return
    if pick == level["options"][0]:
        st.success("Yes! Correct. 💗")
        if not level["answer"] and key not in done:
            finish(key)
            st.rerun()
    else:
        st.info("Not yet. Open the flashcard, read again, and retry.")


def level_page(done):
    track, i = ss.track, ss.number
    levels = TRACKS[track]
    level, key = levels[i], key_of(track, i)
    if not (i == 0 or key in done or key_of(track, i - 1) in done):
        go("map")
        st.rerun()
    left, right = st.columns(2)
    left.button("🗺️ Map", on_click=go, args=("map",))
    right.button("🏡 Home", on_click=go, args=("home",))
    st.header(f"{track} {i+1}: {level['title']}")
    st.caption(WORLDS[level["world"]])
    picture(level["world"], sum(key_of(track, n) in done for n in range(len(levels))) / len(levels))
    card("💡 " + level["idea"])
    card("💼 At work: " + level["work"])
    with st.expander("🃏 Flashcard"):
        st.code(level["card"], language="python" if track == "Python" else "sql")
    if ss.pop(f"party-{key}", False):
        st.balloons()

    if not level["answer"]:
        quiz_box(level, key, done)
    else:
        card("🎯 Your task: " + level["task"])
        if track != "Python":
            with st.expander("🗂️ Practice tables"):
                st.caption("They are fresh on every Run, so you cannot break them. Practice uses SQLite.")
                for name in ("employees", "departments"):
                    st.write(name)
                    view = engine.run_sql(f"SELECT * FROM {name}")
                    show_table(view["columns"], view["rows"])
        elif not level["inputs"]:
            with st.expander("👀 What your screen should show"):
                st.code(engine.run_python(level["answer"])["output"], language="text")
        with st.form(f"form-{key}"):
            code = st.text_area("Your code", value=level["starter"], height=230, key=f"code-{key}")
            typed = "\n".join(level["inputs"])
            if level["inputs"]:
                typed = st.text_area("Input box (one value per line)", value=typed, key=f"input-{key}")
            sent = st.form_submit_button("▶ Run and check")
        if sent:
            if track == "Python":
                good, result = engine.check_python(code, level)
                if level["inputs"]:  # show the learner's own input values
                    result = engine.run_python(code, typed.splitlines())
            else:
                good, result = engine.check_sql(code, level)
            ss[f"last-{key}"] = dict(good=good, result=result, code=code)
            ss.pop(f"step-{key}", None)
            if good and key not in done:
                finish(key)
                st.rerun()
            if not good:
                ss[f"tries-{key}"] = ss.get(f"tries-{key}", 0) + 1
        tries = ss.get(f"tries-{key}", 0)
        if i == 0 or tries >= 1:
            card("🐣 Hint 1: " + level["hint1"], "hint")
        if tries >= 2:
            card("🐥 Hint 2: " + level["hint2"], "hint")
        if tries >= 3:
            with st.expander("🤝 Learn together: one answer"):
                st.code(level["answer"], language="python" if track == "Python" else "sql")
        if f"last-{key}" in ss:
            show_result(track, key, ss[f"last-{key}"])
        if key in done:
            st.subheader("💼 Bonus quiz")
            quiz_box(level, key, done)

    if key in done:
        if i + 1 < len(levels):
            st.button("Next level ➜", on_click=go, args=("level", track, i + 1))
        else:
            st.success(f"👑 You completed every {track} level!")


def show_result(track, key, last):
    result = last["result"]
    if last["good"]:
        st.success("You did it! 🌸")
    elif result["error"]:
        st.warning("A tiny bug: " + result["error"])
    else:
        st.info("It runs, but the task is not complete yet. Read the task and compare.")
    st.subheader("🔍 Watch the computer work")
    if track == "Python":
        if result["output"]:
            st.write("Screen output")
            st.code(result["output"], language="text")
        steps = result["steps"]
        if not steps:
            return
        at = st.slider("Slide through the steps", 1, len(steps), key=f"step-{key}") if len(steps) > 1 else 1
        step = steps[at - 1]
        st.code("\n".join(("👉 " if n == step["line"] else "   ") + line
                          for n, line in enumerate(last["code"].splitlines(), 1)), language="python")
        boxes = "".join(f'<div class="box">📦 <b>{html.escape(k)}</b><br>{html.escape(v)}</div>'
                        for k, v in step["variables"].items())
        st.write("Memory boxes (main program)")
        if boxes:
            st.markdown(f'<div class="boxes">{boxes}</div>', unsafe_allow_html=True)
        else:
            st.caption("No boxes yet.")
        st.write("Screen so far")
        st.code(step["output"] or "(nothing yet)", language="text")
    elif not result["error"]:
        st.caption("A learning picture of the idea, not the database's inner workings.")
        for title, view in engine.sql_story(last["code"]):
            st.write(title)
            show_table(view["columns"], view["rows"])
        for title, view in [("Your result", result), ("Database check after your commands", result["check"])]:
            if view and view["columns"]:
                st.write(title)
                show_table(view["columns"], view["rows"])


def cards_page():
    st.title("🃏 Flashcard Garden")
    st.button("🏡 Home", on_click=go, args=("home",))
    picture(1, .7)
    deck = st.selectbox("Choose a deck", list(CARDS))
    cards = CARDS[deck]
    pos = ss.get(f"pos-{deck}", 0) % len(cards)
    question, answer = cards[pos]
    card(f"Card {pos+1}/{len(cards)}\n\n{question}")
    with st.expander("Think first, then flip 🔄"):
        card(answer, "hint")

    def move(step):
        ss[f"pos-{deck}"] = pos + step

    a, b = st.columns(2)
    a.button("⬅ Back", on_click=move, args=(-1,))
    b.button("Next ➡", on_click=move, args=(1,))


try:
    if not ss.user:
        login_page()
    else:
        done = auth.load_progress(ss.user["email"])
        with st.sidebar:
            st.write("🌷 Take a break whenever you like.")
            st.button("Sign out", on_click=sign_out)
            with st.expander("Delete my account"):
                with st.form("delete"):
                    password = st.text_input("Password", type="password")
                    sure = st.checkbox("Delete my account and progress")
                    if st.form_submit_button("Delete") and sure:
                        message = auth.delete_account(ss.user["email"], password)
                        if message:
                            st.error(message)
                        else:
                            ss.clear()
                            st.rerun()
        if ss.page == "map":
            map_page(done)
        elif ss.page == "level":
            level_page(done)
        elif ss.page == "cards":
            cards_page()
        else:
            home_page(done)
except sqlite3.Error:
    st.error("The garden's save file could not be used. Check folder permissions and try again.")
