#!/usr/bin/env python3
import json
import sys
from pathlib import Path

from validate_artifact import validate_chain


ROOT = Path(__file__).resolve().parents[1]


def fail(message):
    print(f"FAIL: {message}", file=sys.stderr)
    return 1


def main():
    if len(sys.argv) != 2:
        return fail("usage: python scripts/create_archive_record.py CHAT-000001")

    chat_id = sys.argv[1]
    archive_path = ROOT / "artifacts" / "archive_records" / f"{chat_id}.archive_record.json"
    if archive_path.exists():
        return fail(f"archive record already exists: {archive_path.relative_to(ROOT)}")

    try:
        artifacts = validate_chain(chat_id, require_all=True)
    except Exception as exc:
        return fail(str(exc))

    if artifacts["review_record"].get("review_status") != "APPROVED":
        return fail("review_status must be APPROVED")

    archive = {
        "schema_version": "mvs-1",
        "artifact_id": f"ARCHIVE-{chat_id}",
        "artifact_type": "archive_record",
        "chat_id": chat_id,
        "manifest_artifact_id": f"MANIFEST-{chat_id}",
        "extraction_artifact_id": f"EXTRACTION-{chat_id}",
        "review_artifact_id": f"REVIEW-{chat_id}",
        "routing_artifact_id": f"ROUTING-{chat_id}",
        "archive_status": "ARCHIVED",
        "archive_notes": "MVS archive record created after successful validation of prior artifacts.",
        "ownership_claim": "NONE"
    }

    archive_path.write_text(json.dumps(archive, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: created {archive_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
