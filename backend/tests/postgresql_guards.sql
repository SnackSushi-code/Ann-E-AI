-- Disposable CI database only.
BEGIN;
DO $version_check$
BEGIN
    IF current_setting('server_version_num')::int / 10000 <> 16 THEN
        RAISE EXCEPTION 'Expected PostgreSQL 16';
    END IF;
END;
$version_check$;
INSERT INTO nodes VALUES ('a',1,1), ('b',1,1);
INSERT INTO agents (node_id,agent_id,role,parent_id) VALUES
    ('a','root','anne',NULL), ('a','lead','ceo','root'),
    ('a','m','manager','lead'), ('a','w','worker','m'),
    ('b','root','anne',NULL), ('b','lead','ceo','root');
INSERT INTO audit_events VALUES ('sys','b',NULL,1,CURRENT_TIMESTAMP,'idle','INTERNAL');
INSERT INTO audit_events VALUES ('e','a','w',1,CURRENT_TIMESTAMP,'idle','INTERNAL');
DO $$
DECLARE
    command_text text;
BEGIN
    BEGIN
        UPDATE agents SET parent_id='w' WHERE agent_id='m';
        RAISE EXCEPTION 'cycle accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;
    FOREACH command_text IN ARRAY ARRAY[
        'UPDATE audit_events SET event_kind=''changed''',
        'DELETE FROM audit_events',
        'TRUNCATE audit_events'
    ] LOOP
        BEGIN
            EXECUTE command_text;
            RAISE EXCEPTION 'mutation accepted: %', command_text;
        EXCEPTION WHEN check_violation THEN
            IF SQLERRM <> 'audit events are append-only' THEN RAISE; END IF;
        END;
    END LOOP;
END;
$$;
-- Verify exact failure categories without catching assertion errors.
CREATE FUNCTION public.anne_test_rejection(command_text text, expected text)
RETURNS void LANGUAGE plpgsql AS $expected_failure$
BEGIN
    BEGIN
        EXECUTE command_text;
    EXCEPTION WHEN OTHERS THEN
        IF SQLSTATE = expected THEN RETURN; END IF;
        RAISE;
    END;
    RAISE EXCEPTION 'Expected rejection %', expected;
END;
$expected_failure$;
SELECT public.anne_test_rejection($q$INSERT INTO agents VALUES ('a','c','ceo','root')$q$, '23505');
SELECT public.anne_test_rejection($q$INSERT INTO agents VALUES ('a','r','anne',NULL)$q$, '23505');
SELECT public.anne_test_rejection($q$INSERT INTO agents VALUES ('b','x','worker','m')$q$, '23503');
SELECT public.anne_test_rejection($q$INSERT INTO agents VALUES ('a','x','worker','lead')$q$, '23503');
SELECT public.anne_test_rejection($q$INSERT INTO nodes VALUES ('c',0,1)$q$, '23514');
SELECT public.anne_test_rejection($q$INSERT INTO nodes VALUES ('c',1,-1)$q$, '23514');
SELECT public.anne_test_rejection($q$INSERT INTO audit_events VALUES
    ('x','b','w',2,now(),'idle','PUBLIC')$q$, '23503');
SELECT public.anne_test_rejection($q$INSERT INTO audit_events VALUES
    ('x','a','w',1,now(),'idle','PUBLIC')$q$, '23505');
SELECT public.anne_test_rejection($q$INSERT INTO audit_events VALUES
    ('x','a','w',0,now(),'idle','PUBLIC')$q$, '23514');
SELECT public.anne_test_rejection($q$INSERT INTO audit_events VALUES
    ('x','a','w',2,now(),'idle','UNKNOWN')$q$, '23514');

-- Temporary role exists only in this disposable test transaction.
CREATE ROLE anne_test_writer NOLOGIN;
GRANT USAGE ON SCHEMA public TO anne_test_writer;
GRANT INSERT ON audit_events TO anne_test_writer;
SET LOCAL ROLE anne_test_writer;
INSERT INTO audit_events VALUES ('new','a','w',2,now(),'idle','PUBLIC');
SELECT public.anne_test_rejection('UPDATE audit_events SET event_kind=''x''', '42501');
SELECT public.anne_test_rejection('DELETE FROM audit_events', '42501');
SELECT public.anne_test_rejection('TRUNCATE audit_events', '42501');
SELECT public.anne_test_rejection('ALTER TABLE audit_events DISABLE TRIGGER ALL', '42501');
RESET ROLE;
DO $audit_count$
BEGIN
    IF (SELECT count(*) FROM audit_events) <> 3 THEN RAISE EXCEPTION 'unexpected audit count'; END IF;
END;
$audit_count$;
ROLLBACK;
