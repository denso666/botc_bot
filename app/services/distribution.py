"""
BOTC official role distribution by player count.
Source: https://wiki.bloodontheclocktower.com/Setup
"""

# Official distribution table: {player_count: (townsfolk, outsiders, minions, demons)}
DISTRIBUTION_TABLE: dict[int, tuple[int, int, int, int]] = {
    5:  (3, 0, 1, 1),
    6:  (3, 1, 1, 1),
    7:  (5, 0, 1, 1),
    8:  (5, 1, 1, 1),
    9:  (5, 2, 1, 1),
    10: (7, 0, 2, 1),
    11: (7, 1, 2, 1),
    12: (7, 2, 2, 1),
    13: (9, 0, 3, 1),
    14: (9, 1, 3, 1),
    15: (9, 2, 3, 1),
}

MIN_PLAYERS = min(DISTRIBUTION_TABLE)
MAX_PLAYERS = max(DISTRIBUTION_TABLE)


def get_distribution(player_count: int) -> dict | None:
    """
    Return the role distribution for a given player count.
    Returns None if the count is out of the supported range.
    """
    if player_count not in DISTRIBUTION_TABLE:
        return None

    townsfolk, outsiders, minions, demons = DISTRIBUTION_TABLE[player_count]
    return {
        "players": player_count,
        "townsfolk": townsfolk,
        "outsiders": outsiders,
        "minions": minions,
        "demons": demons,
    }


def format_distribution(player_count: int) -> str:
    """Return a human-readable distribution string for WhatsApp."""
    dist = get_distribution(player_count)

    if dist is None:
        return (
            f"⚠️ No distribution available for {player_count} players. "
            f"BOTC supports {MIN_PLAYERS}–{MAX_PLAYERS} players."
        )

    lines = [
        f"📊 *Distribution for {player_count} players:*",
        f"  🔵 Townsfolk: {dist['townsfolk']}",
        f"  🟡 Outsiders: {dist['outsiders']}",
        f"  🔴 Minions:   {dist['minions']}",
        f"  ☠️  Demons:    {dist['demons']}",
    ]
    return "\n".join(lines)
