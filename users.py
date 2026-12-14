from storage import get_connection


def _get_aliases(conn, user_id: str) -> list[str]:
    """Returns all aliases for a user, using an already-open connection."""
    cursor = conn.execute("SELECT alias FROM user_aliases WHERE user_id = ?", (user_id,))
    return [row["alias"] for row in cursor.fetchall()]


def get_user(user_id: str) -> dict | None:
    """
    Retrieve a user from the database by their ID.

    Args:
        user_id (str): The ID of the user to retrieve.

    Returns:
        dict | None: A dictionary containing user information if found, otherwise None.

    """
    with get_connection() as conn:
        cursor = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user_row = cursor.fetchone()
        if user_row is None:
            return None

        return dict(user_row) | {"aliases": _get_aliases(conn, user_id)}


def find_user(name: str) -> dict | None:
    """
    Search for a user in the database by any of their aliases (display names are stored as aliases too).

    Args:
        name (str): The display name or alias of the user to search for. Case-insensitive.

    Returns:
        dict | None: A dictionary containing user information if found, otherwise None.

    """
    name = name.strip()

    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT users.* FROM users "
            "JOIN user_aliases ON users.id = user_aliases.user_id "
            "WHERE user_aliases.alias = ?",
            (name,),
        )
        user_row = cursor.fetchone()
        if user_row is None:
            return None

        return dict(user_row) | {"aliases": _get_aliases(conn, user_row["id"])}
