from app.database.connection import get_connection

def get_all_incidents():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT incidents_id, title, priority, status

                FROM incidents
                ORDER BY incidents_id
                """
            )

            rows = cursor.fetchall()

            incidents = []

            for row in rows:
                incidents.append({
                    "incidents_id": row[0],
                    "title": row[1],
                    "priority": row[2],
                    "status": row[3]
                })

            return incidents
    finally:
        connection.close()


def get_incident_by_id(incident_id: str):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT incidents_id, title, priority, status
                FROM incidents
                WHERE LOWER(incidents_id) = LOWER(%s)
                """,
                (incident_id.strip(),)

            )

            row = cursor.fetchone()

            if row is None:
                return None
            return {
                "incident_id": row[0],
                "title": row[1],
                "priority": row[2],
                "status": row[3]
            }

    finally:
        connection.close()

def get_incidents_by_priority(priority: str):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT incidents_id, title, priority, status
                FROM incidents
                WHERE LOWER(priority) = LOWER(%s)
                ORDER BY incidents_id
                """,
                (priority,)

            )

            rows = cursor.fetchall()

            incidents = []

            for row in rows:
                incidents.append({
                    "incidents_id": row[0],
                    "title": row[1],
                    "priority": row[2],
                    "status": row[3]

                })

            return incidents
    finally:
        connection.close()

def create_incident(incident: dict):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO incidents (incidents_id, title, priority, status)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    incident["incident_id"],
                    incident["title"],
                    incident["priority"],
                    incident["status"]
                )

            )
        connection.commit()

        return incident
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

def update_incident(incident_id: str, incident: dict):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE incidents
                SET title = %s,
                    priority = %s,
                    status = %s
                WHERE incidents_id = %s
                """,
                (
                    incident["title"],
                    incident["priority"],
                    incident["status"],
                    incident_id

                )
            )

            if cursor.rowcount == 0:
                connection.rollback()
                return None
        connection.commit()

        return {
            "incident_id": incident_id,
            "title": incident["title"],
            "priority": incident["priority"],
            "status": incident["status"]
        }
    finally:
        connection.close()

def delete_incident(incident_id: str):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM incidents
                WHERE incidents_id = %s
                """,
                (incident_id,)
            )

            deleted = cursor.rowcount > 0

        connection.commit()
        return deleted

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
