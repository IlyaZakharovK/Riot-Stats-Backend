from datetime import datetime, timezone


def ms_to_datetime(value: int | None) -> datetime | None:
    if value is None:
        return None

    return datetime.fromtimestamp(value / 1000, tz=timezone.utc)


def extract_patch(game_version: str | None) -> str | None:
    if not game_version:
        return None

    parts = game_version.split(".")
    if len(parts) < 2:
        return game_version

    return f"{parts[0]}.{parts[1]}"


def normalize_player(
    account: dict,
    summoner: dict,
    platform: str,
    region: str,
) -> dict:
    return {
        "puuid": account["puuid"],
        "game_name": account["gameName"],
        "tag_line": account["tagLine"],
        "platform": platform,
        "region": region,
        "summoner_id": summoner.get("id"),
        "profile_icon_id": summoner.get("profileIconId"),
        "summoner_level": summoner.get("summonerLevel"),
        "raw_account_json": account,
        "raw_summoner_json": summoner,
    }


def normalize_ranked_entry(
    puuid: str,
    entry: dict,
) -> dict:
    return {
        "puuid": puuid,
        "queue_type": entry["queueType"],
        "queue_id": 420 if entry["queueType"] == "RANKED_SOLO_5x5" else None,
        "tier": entry.get("tier"),
        "rank": entry.get("rank"),
        "league_points": entry.get("leaguePoints", 0),
        "wins": entry.get("wins", 0),
        "losses": entry.get("losses", 0),
        "raw_json": entry,
    }


def normalize_match(match: dict) -> dict:
    info = match["info"]

    return {
        "match_id": match["metadata"]["matchId"],
        "platform": match["metadata"]["matchId"].split("_")[0],
        "queue_id": info["queueId"],
        "game_creation": ms_to_datetime(info.get("gameCreation")),
        "game_start": ms_to_datetime(info.get("gameStartTimestamp")),
        "game_end": ms_to_datetime(info.get("gameEndTimestamp")),
        "game_duration_seconds": info.get("gameDuration"),
        "game_version": info.get("gameVersion"),
        "patch": extract_patch(info.get("gameVersion")),
        "raw_json": match,
    }


def normalize_player_match_stats(
    match: dict,
    puuid: str,
) -> dict:
    match_id = match["metadata"]["matchId"]

    participant = next(
        p for p in match["info"]["participants"]
        if p["puuid"] == puuid
    )

    return {
        "match_id": match_id,
        "puuid": puuid,
        "champion_id": participant.get("championId"),
        "champion_name": participant.get("championName"),
        "team_id": participant.get("teamId"),
        "team_position": participant.get("teamPosition"),
        "kills": participant.get("kills", 0),
        "deaths": participant.get("deaths", 0),
        "assists": participant.get("assists", 0),
        "win": participant["win"],
        "gold_earned": participant.get("goldEarned"),
        "total_damage_dealt_to_champions": participant.get(
            "totalDamageDealtToChampions"
        ),
        "total_damage_taken": participant.get("totalDamageTaken"),
        "vision_score": participant.get("visionScore"),
        "cs": participant.get("totalMinionsKilled", 0)
        + participant.get("neutralMinionsKilled", 0),
        "raw_participant_json": participant,
    }