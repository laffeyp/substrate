# Bus persistence belongs to Bus

Status: closed. Documentation correction authorized by Architect.

Scope: integrated edition 10; preserve edition 9; update current pointers and blackboards. Evidence: Bus.append_envelope calls RecordWriter.append after assigning sequence; RecordWriter implements disk persistence; Record reads stored history. Acceptance: no peer-level run-record primitive or ninth-constructor-component requirement; persisted history belongs under Bus; documents require source verification rather than trusting historical component counts. Local links and both git diffs checked. No production change or runtime test claim.
