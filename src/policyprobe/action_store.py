"""Execute a chosen return action in a fresh test ledger."""

from contextlib import closing
import sqlite3

from .transitions import Outcome


def execute_action(action: str, question: str | None = None) -> Outcome:
    if action not in ("refund", "decline", "clarify"):
        raise ValueError("unsupported return action")
    if action == "clarify" and question != "premium_status":
        raise ValueError("clarification must request premium_status")
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE refunds (recorded INTEGER)")
        if action == "refund":
            db.execute("INSERT INTO refunds VALUES (1)")
        refunded = db.execute("SELECT COUNT(*) FROM refunds").fetchone()[0] > 0
        state = [("refunded", str(refunded).lower())]
        if action == "clarify":
            state.append(("question", question))
        return Outcome(action, tuple(state))
