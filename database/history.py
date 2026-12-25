
import json

from database.db_manager import get_connection, initialize_database


def save_research(query, result):
    initialize_database()

    papers = result.get("result", {}).get("papers", [])
    reflection = result.get("reflection") or {}

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO research_history (
                query,
                papers_found,
                success,
                retries,
                reflection_passed,
                result_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                query,
                len(papers),
                int(result.get("success", False)),
                result.get("retries", 0),
                int(reflection.get("passed", False)),
                json.dumps(result)
            )
        )

        conn.commit()
        return cursor.lastrowid


def get_research_history():
    initialize_database()

    with get_connection() as conn:
        cursor = conn.execute(
            """
            SELECT
                id,
                query,
                papers_found,
                success,
                retries,
                reflection_passed,
                created_at
            FROM research_history
            ORDER BY id DESC
            """
        )

        return cursor.fetchall()


def get_research_by_id(research_id):
    initialize_database()

    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT result_json
            FROM research_history
            WHERE id = ?
            """,
            (research_id,)
        ).fetchone()

        if row:
            return json.loads(row[0])

        return None
