"""Lightweight schema checks. Run with: python -m unittest discover -s tests"""
import sqlite3
import unittest

class DatabaseConstraintTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript("""
        CREATE TABLE teams(team_id INTEGER PRIMARY KEY, team_name TEXT UNIQUE NOT NULL,
                           project_title TEXT NOT NULL, member_names TEXT NOT NULL, contact TEXT NOT NULL);
        CREATE TABLE judges(judge_id INTEGER PRIMARY KEY, judge_name TEXT NOT NULL, organisation TEXT NOT NULL);
        CREATE TABLE scores(score_id INTEGER PRIMARY KEY, team_id INTEGER NOT NULL, judge_id INTEGER NOT NULL,
          innovation REAL NOT NULL CHECK(innovation BETWEEN 0 AND 10),
          technical REAL NOT NULL CHECK(technical BETWEEN 0 AND 10),
          presentation REAL NOT NULL CHECK(presentation BETWEEN 0 AND 10),
          impact REAL NOT NULL CHECK(impact BETWEEN 0 AND 10),
          UNIQUE(team_id,judge_id),
          FOREIGN KEY(team_id) REFERENCES teams(team_id),
          FOREIGN KEY(judge_id) REFERENCES judges(judge_id));
        INSERT INTO teams VALUES(1,'Team A','Project A','A, B','a@example.com');
        INSERT INTO judges VALUES(1,'Judge A','Org A');
        """)
    def tearDown(self):
        self.conn.close()
    def test_valid_score(self):
        self.conn.execute("INSERT INTO scores(team_id,judge_id,innovation,technical,presentation,impact) VALUES(1,1,8,9,7,8)")
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM scores").fetchone()[0],1)
    def test_duplicate_judge_team_is_rejected(self):
        sql="INSERT INTO scores(team_id,judge_id,innovation,technical,presentation,impact) VALUES(1,1,8,9,7,8)"
        self.conn.execute(sql)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(sql)
    def test_out_of_range_score_is_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO scores(team_id,judge_id,innovation,technical,presentation,impact) VALUES(1,1,11,9,7,8)")

if __name__ == "__main__":
    unittest.main()
