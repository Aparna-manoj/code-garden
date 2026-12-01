# Code Garden 2

## Run in VS Code
1. Unzip. File > Open Folder > code_garden_v2
2. Terminal > New Terminal
3. python -m streamlit run app.py
4. Create an account, then log in. Stop with Ctrl+C.

## Inside
- Python: 30 levels. SQL: 31 levels. SQLite: 10 levels. Plus flashcards.
- Levels unlock in order. Progress is saved in garden_users.db.
- Refreshing or closing the page logs you out. Saved levels stay.
- Unfinished typed code, wrong-try counts and hints are not saved.

## Safety (please read)
- Passwords are stored as salted scrypt hashes. The email itself is stored as plain text.
- Learner code runs in a separate process with a time limit, an allow-list and pretend files.
- This is NOT a professional sandbox, and no one can promise "unhackable".
  Memory limits are not applied on Windows. Keep the app on your computer.
  Do not put it online or open it to a network.
- No email verification, password reset or encryption of the database.
  Anyone with access to your computer files can read or delete it.
- Never share garden_users.db. It is listed in .gitignore.
- The font loads from Google Fonts when you are online.

## Add a level
Copy one L(...) or q(...) block in a content file. Then run: python tests.py

## Learning order sources
- Python Tutorial: https://docs.python.org/3.13/tutorial/index.html
- SQLBolt lesson order: https://sqlbolt.com/lesson/select_queries_order_of_execution
- SQLite quirks: https://www.sqlite.org/quirks.html
- SQLite autoincrement: https://www.sqlite.org/autoinc.html
- Passwords: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
The order is adapted, not copied. The SQLite path order is my own design.
