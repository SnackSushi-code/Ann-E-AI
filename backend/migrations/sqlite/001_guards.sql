-- Run in the same executescript call as 001_foundation.sql.
CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit_events
BEGIN SELECT RAISE(ABORT, 'audit events are append-only'); END;
CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit_events
BEGIN SELECT RAISE(ABORT, 'audit events are append-only'); END;
-- REPLACE can implicitly remove a row even without recursive delete triggers.
CREATE TRIGGER audit_no_replace BEFORE INSERT ON audit_events
WHEN EXISTS (SELECT 1 FROM audit_events WHERE event_id = NEW.event_id)
  OR EXISTS (SELECT 1 FROM audit_events WHERE rowid = NEW.rowid)
  OR EXISTS (SELECT 1 FROM audit_events
             WHERE node_id = NEW.node_id AND sequence_no = NEW.sequence_no)
BEGIN SELECT RAISE(ABORT, 'duplicate audit event'); END;
INSERT INTO schema_versions VALUES (1);
COMMIT;
