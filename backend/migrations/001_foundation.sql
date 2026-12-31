-- Fresh databases only. Complete this transaction with the engine-specific guard file.
BEGIN;
CREATE TABLE schema_versions (version INTEGER PRIMARY KEY);
CREATE TABLE nodes (
    node_id TEXT PRIMARY KEY NOT NULL,
    config_revision INTEGER NOT NULL CHECK (config_revision > 0),
    policy_revision INTEGER NOT NULL CHECK (policy_revision > 0)
);
CREATE TABLE agents (
    node_id TEXT NOT NULL REFERENCES nodes(node_id),
    agent_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('anne','ceo','manager','worker')),
    parent_id TEXT,
    required_parent_role TEXT GENERATED ALWAYS AS (
        CASE role WHEN 'ceo' THEN 'anne' WHEN 'manager' THEN 'ceo'
                  WHEN 'worker' THEN 'manager' END
    ) STORED,
    PRIMARY KEY (node_id, agent_id),
    UNIQUE (node_id, agent_id, role),
    FOREIGN KEY (node_id, parent_id, required_parent_role)
        REFERENCES agents(node_id, agent_id, role),
    CHECK ((role = 'anne') = (parent_id IS NULL)),
    CHECK (parent_id <> agent_id)
);
CREATE UNIQUE INDEX single_leader_per_role ON agents(node_id, role)
    WHERE role IN ('anne', 'ceo');
CREATE TABLE audit_events (
    event_id TEXT PRIMARY KEY NOT NULL,
    node_id TEXT NOT NULL REFERENCES nodes(node_id),
    agent_id TEXT,
    sequence_no BIGINT NOT NULL CHECK (sequence_no > 0),
    occurred_at TIMESTAMP WITH TIME ZONE NOT NULL,
    event_kind TEXT NOT NULL,
    classification TEXT NOT NULL CHECK (classification IN ('PUBLIC','INTERNAL','FINANCIAL','RESTRICTED')),
    UNIQUE (node_id, sequence_no),
    FOREIGN KEY (node_id, agent_id) REFERENCES agents(node_id, agent_id)
);
