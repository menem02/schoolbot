import sqlite3
from datetime import datetime
from config import DATABASE 


class DatabaseManager:
    def __init__(self, database):
        self.database = database
        self.connection = sqlite3.connect(database , check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
        


    def create_tables(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id BIGINT UNIQUE NOT NULL,
                first_name VARCHAR(100),
                last_name VARCHAR(100),
                username VARCHAR(100),
                role VARCHAR(20) CHECK (role IN ('student', 'admin')) DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')

            conn.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

        ''')

            conn.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL,
                course_id INTEGER REFERENCES courses(id) ON DELETE CASCADE
            );

        ''')
            
            conn.execute('''
            CREATE TABLE IF NOT EXISTS student_group (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                group_id INTEGER REFERENCES groups(id) ON DELETE CASCADE,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, group_id)
            );

        ''')
            
            conn.execute('''
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER REFERENCES courses(id) ON DELETE CASCADE,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                lesson_date DATE NOT NULL,
                lesson_time TIME NOT NULL,
                duration_minutes INTEGER,
                meeting_link TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
            conn.execute('''
            CREATE TABLE IF NOT EXISTS homework (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id INTEGER REFERENCES lessons(id) ON DELETE CASCADE,
                description TEXT NOT NULL,
                deadline TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
            
            conn.execute('''
            CREATE TABLE IF NOT EXISTS homework_submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                homework_id INTEGER REFERENCES homework(id) ON DELETE CASCADE,
                student_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                grade INTEGER CHECK (grade BETWEEN 0 AND 100),
                feedback TEXT,
                UNIQUE(homework_id, student_id)
            );

        ''')


            conn.execute('''
            CREATE TABLE IF NOT EXISTS points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER REFERENCES users(id) ON DELETE CASCADE UNIQUE,
                points INTEGER DEFAULT 0
            );

        ''')
            conn.execute('''
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                points_required INTEGER NOT NULL
            );

        ''')




            conn.execute('''
            CREATE TABLE IF NOT EXISTS student_achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                achievement_id INTEGER REFERENCES achievements(id) ON DELETE CASCADE,
                received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(student_id, achievement_id)
            );


        ''')
            conn.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );


        ''')
            conn.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

        ''')
            conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_users_telegram_id ON users(telegram_id);
        ''')
            conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_lessons_date ON lessons(lesson_date);
        ''')

            conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_homework_deadline ON homework(deadline);
        ''')
            conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_points_student ON points(student_id);
        ''')

            conn.commit()
    def add_user(self, telegram_id, first_name, last_name, username, role="student"):
        try:
            self.cursor.execute("""
                INSERT INTO users (telegram_id, first_name, last_name, username, role)
                VALUES (?, ?, ?, ?, ?)
            """, (telegram_id, first_name, last_name, username, role))
            self.connection.commit()
        except sqlite3.IntegrityError:
            pass

    def get_user(self, telegram_id):
        self.cursor.execute("""
            SELECT * FROM users WHERE telegram_id = ?
        """, (telegram_id,))
        return self.cursor.fetchone()

    def add_course(self, title, description):
        self.cursor.execute("""
            INSERT INTO courses (title, description)
            VALUES (?, ?)
        """, (title, description))
        self.connection.commit()

    def get_courses(self):
        self.cursor.execute("""
            SELECT * FROM courses WHERE is_active = 1
        """)
        return self.cursor.fetchall()

    def add_lesson(self, course_id, title, description, date, time, duration, link):
        self.cursor.execute("""
            INSERT INTO lessons 
            (course_id, title, description, lesson_date, lesson_time, duration_minutes, meeting_link)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (course_id, title, description, date, time, duration, link))
        self.connection.commit()


    def get_schedule(self):
        self.cursor.execute("""
            SELECT lessons.*, courses.title AS course_title
            FROM lessons
            JOIN courses ON lessons.course_id = courses.id
            ORDER BY lesson_date, lesson_time
        """)
        return self.cursor.fetchall()



    def add_homework(self, lesson_id, description, deadline):
        self.cursor.execute("""
            INSERT INTO homework (lesson_id, description, deadline)
            VALUES (?, ?, ?)
        """, (lesson_id, description, deadline))
        self.connection.commit()


    def get_homework_by_lesson(self, lesson_id):
        self.cursor.execute("""
            SELECT * FROM homework WHERE lesson_id = ?
        """, (lesson_id,))
        return self.cursor.fetchall()


    def add_points(self, student_id, amount):
        self.cursor.execute("""
            INSERT INTO points (student_id, points)
            VALUES (?, ?)
            ON CONFLICT(student_id) 
            DO UPDATE SET points = points + ?
        """, (student_id, amount, amount))
        self.connection.commit()

    def get_points(self, student_id):
        self.cursor.execute("""
            SELECT points FROM points WHERE student_id = ?
        """, (student_id,))
        result = self.cursor.fetchone()
        return result["points"] if result else 0















if __name__ == '__main__':
    manager = DatabaseManager(DATABASE)
    manager.create_tables()
    manager.add_user(123456789, "Ivan", "Ivanov", "ivan_ivanov")
    user = manager.get_user(123456789)

    print(dict(user))

