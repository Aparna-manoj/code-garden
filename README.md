# Code Garden

An interactive, gamified web application built with **Python** and **Streamlit** to practice **Python**, **SQL**, and **SQLite** step by step through hands-on coding challenges and flashcards.

## Features
- **Structured Curriculum:** 30 Python levels, 31 SQL levels, and 10 SQLite levels, plus interactive flashcards.
- **Progressive Unlocking:** Levels unlock sequentially as you solve each challenge.
- **Progress Tracking:** User accounts and completed levels are saved in `garden_users.db`. Refreshing or closing the browser logs out your current session while keeping completed levels saved *(unfinished code drafts, attempt counts, and viewed hints are not saved)*.

## Run Locally in VS Code
1. Clone or download this repository and open the folder in VS Code (`File > Open Folder`).
2. Open a terminal (`Terminal > New Terminal`) and run `pip install -r requirements.txt`.
3. Start the app using `py -m streamlit run app.py` on Windows (or `python3 -m streamlit run app.py` on macOS/Linux).
4. Create an account and log in to begin. Press `Ctrl + C` in the terminal to stop the app.

## Learning Order & References
- Python Tutorial: https://docs.python.org/3.13/tutorial/index.html
- SQLBolt lesson order: https://sqlbolt.com/lesson/select_queries_order_of_execution
- SQLite quirks: https://www.sqlite.org/quirks.html
- SQLite autoincrement: https://www.sqlite.org/autoinc.html

The curriculum order is adapted rather than copied, and the SQLite path order is my own design.
