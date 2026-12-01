"""Practice database and the helper used to write levels."""

SETUP = """
CREATE TABLE departments(dept_id INTEGER PRIMARY KEY, dept_name TEXT NOT NULL);
INSERT INTO departments VALUES (1,'HR'),(2,'IT'),(3,'Sales'),(4,'Design');
CREATE TABLE employees(emp_id INTEGER PRIMARY KEY, name TEXT NOT NULL, dept_id INTEGER,
  salary INTEGER, city TEXT, join_date TEXT, email TEXT);
INSERT INTO employees VALUES
 (1,'Anu',1,30000,'Kannur','2022-03-10','anu@gmail.com'),
 (2,'Diya',2,55000,'Kochi','2021-07-01','diya@yahoo.com'),
 (3,'Meera',2,72000,'Kannur','2020-01-15','meera@gmail.com'),
 (4,'Nila',3,42000,'Thrissur','2023-06-20','nila@gmail.com'),
 (5,'Priya',3,48000,'Kochi','2022-11-05',NULL),
 (6,'Sara',NULL,38000,'Kannur','2024-02-12','sara@gmail.com');
"""


def level(world, title, idea, work, card, task, starter, answer, hint1, hint2,
          quiz, right, wrong1, wrong2, need=(), inputs=(), hidden=(), check=None):
    """answer='' makes a reading level: pass it with the quiz. right = correct choice."""
    return dict(world=world, title=title, idea=idea, work=work, card=card, task=task,
                starter=starter, answer=answer, hint1=hint1, hint2=hint2, quiz=quiz,
                options=[right, wrong1, wrong2], need=list(need), inputs=list(inputs),
                hidden=list(hidden), check=check)
