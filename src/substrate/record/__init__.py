# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run record: what writes, reads, follows, locks and replays it, and its errors."""

from .blobstore import BlobStore
from .exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    RecordNotAtRestError,
    ReplayError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedFrameVersionError,
)
from .framing import frame
from .inputs import check_input
from .live import LiveRecord, attach
from .locking import acquire_lock, release_lock
from .read_model import Explanation, Record, RunSpan
from .record_reader import (
    has_torn_tail,
    hot_segment,
    load_envelopes,
    read_first_envelope,
    read_last_envelope,
    read_range,
    read_record,
    recover_and_read,
    recover_open_segment,
    resolve_blob_payload,
)
from .record_writer import (
    BLOB_THRESHOLD_BYTES,
    Always,
    FsyncPolicy,
    Interval,
    NoFsync,
    RecordWriter,
)
from .replay import HashMismatch, ReplayLevel, ReplayResult, assert_replayable
from .sidecar import DiagnosticSidecar, WriterStatsSidecar, read_sidecar

__all__ = [
    "Always",
    "BLOB_THRESHOLD_BYTES",
    "BlobStore",
    "DiagnosticSidecar",
    "Explanation",
    "FrameTooLargeError",
    "FsyncPolicy",
    "HashMismatch",
    "Interval",
    "LiveRecord",
    "NoFsync",
    "Record",
    "RecordIncompleteError",
    "RecordNotAtRestError",
    "RecordWriter",
    "ReplayError",
    "ReplayLevel",
    "ReplayResult",
    "RunSpan",
    "SegmentDamagedError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedFrameVersionError",
    "WriterStatsSidecar",
    "acquire_lock",
    "assert_replayable",
    "attach",
    "check_input",
    "frame",
    "has_torn_tail",
    "hot_segment",
    "load_envelopes",
    "read_first_envelope",
    "read_last_envelope",
    "read_range",
    "read_record",
    "read_sidecar",
    "recover_and_read",
    "recover_open_segment",
    "release_lock",
    "resolve_blob_payload",
]
