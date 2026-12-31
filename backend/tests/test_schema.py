import sqlite3
import unittest
from unittest.mock import patch

from anne import storage


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.db = storage.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_enforcement_on_each_connection(self):
        other = storage.connect(":memory:")
        self.addCleanup(other.close)
        for db in (self.db, other):
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone(), (1,))

    def test_disabled_guard(self):
        self.db.execute("PRAGMA foreign_keys=OFF")
        with self.assertRaises(RuntimeError):
            storage.install_empty(self.db)

    def test_failed_migration_rolls_back(self):
        with patch("pathlib.Path.read_text", side_effect=["BEGIN; CREATE TABLE t(x);", "BAD SQL;"]):
            with self.assertRaises(sqlite3.Error):
                storage.install_empty(self.db)
        self.assertFalse(self.db.in_transaction)
        self.assertIsNone(self.db.execute("SELECT 1 FROM sqlite_schema").fetchone())

    def test_no_reinstall(self):
        storage.install_empty(self.db)
        with self.assertRaises(RuntimeError):
            storage.install_empty(self.db)

    def test_preserves_caller_transaction(self):
        self.db.execute("BEGIN")
        with self.assertRaises(RuntimeError):
            storage.install_empty(self.db)
        self.assertTrue(self.db.in_transaction)


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.db = storage.connect(":memory:")
        self.addCleanup(self.db.close)
        storage.install_empty(self.db)
        self.db.execute("INSERT INTO nodes VALUES ('a',1,1),('b',1,1)")
        self.db.execute("INSERT INTO agents VALUES ('a','root','anne',NULL)")
        self.db.execute("INSERT INTO agents VALUES ('a','lead','ceo','root')")

    def test_reporting_cycle(self):
        self.db.execute("INSERT INTO agents VALUES ('a','m','manager','lead')")
        self.db.execute("INSERT INTO agents VALUES ('a','w','worker','m')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE agents SET parent_id='w' WHERE agent_id='m'")

    def test_invalid_reporting_lines(self):
        for row in [
            ("w", "worker", "lead"),
            ("m", "manager", None),
            ("x", "worker", "x"),
            ("c", "ceo", "root"),
            ("r", "anne", None),
        ]:
            with self.subTest(row=row), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("INSERT INTO agents VALUES ('a',?,?,?)", row)

    def test_leaders_per_node(self):
        self.db.execute("INSERT INTO agents VALUES ('b','root','anne',NULL)")
        self.db.execute("INSERT INTO agents VALUES ('b','lead','ceo','root')")

    def test_invalid_revisions(self):
        for revisions in [(0, 1), (1, -1)]:
            with self.subTest(revisions=revisions), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("INSERT INTO nodes VALUES ('c',?,?)", revisions)

    def test_system_event_and_scope(self):
        sql = "INSERT INTO audit_events VALUES (?,'b',?,?,CURRENT_TIMESTAMP,'idle','PUBLIC')"
        self.db.execute(sql, ("system", None, 1))
        for row in [("bad", "lead", 2), ("zero", None, 0), ("negative", None, -1)]:
            with self.subTest(row=row), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(sql, row)

    def test_audit_preservation(self):
        insert = "INSERT INTO audit_events VALUES ('e','a','lead',1,CURRENT_TIMESTAMP,'idle','INTERNAL')"
        self.db.execute(insert)
        for statement in [
            "UPDATE audit_events SET event_kind='changed'",
            "DELETE FROM audit_events",
            "REPLACE INTO audit_events SELECT * FROM audit_events",
            "REPLACE INTO audit_events VALUES ('other','a','lead',1,CURRENT_TIMESTAMP,'changed','PUBLIC')",
            insert + " ON CONFLICT(event_id) DO UPDATE SET event_kind='changed'",
        ]:
            with self.subTest(statement=statement), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(statement)
        rows = self.db.execute("SELECT event_id,event_kind FROM audit_events").fetchall()
        self.assertEqual(rows, [("e", "idle")])

    def test_identity_scope(self):
        self.db.execute("INSERT INTO agents VALUES ('a','m','manager','lead')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO agents VALUES ('b','w','worker','m')")

    def test_audit(self):
        sql = "INSERT INTO audit_events VALUES (?, 'a','lead',?,CURRENT_TIMESTAMP,'idle',?)"
        self.db.execute(sql, ("first", 1, "INTERNAL"))
        for values in [("repeat", 1, "PUBLIC"), ("unknown", 2, "UNKNOWN")]:
            with self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(sql, values)

    def test_version(self):
        self.assertEqual(self.db.execute("SELECT version FROM schema_versions").fetchall(), [(1,)])
