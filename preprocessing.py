
import pandas as pd


def prepare_anime_features(anime, feature_columns):
    # Start with all expected features set to zero
    features = pd.DataFrame(
        0,
        index=[0],
        columns=feature_columns
    )

    # Numerical features
    start_date = anime.get("startDate") or {}

    features["release_year"] = (
        start_date.get("year")
        if start_date.get("year") is not None
        else 0
    )

    features["episodes"] = (
        anime.get("episodes")
        if anime.get("episodes") is not None
        else None
    )

    features["duration"] = (
        anime.get("duration")
        if anime.get("duration") is not None
        else None
    )

    features["season_year"] = (
        anime.get("seasonYear")
        if anime.get("seasonYear") is not None
        else 0
    )

    # Season
    season = anime.get("season")

    if season:
        column = f"season_{season}"

        if column in feature_columns:
            features[column] = 1

    # Country
    country = anime.get("countryOfOrigin")

    if country:
        column = f"country_{country}"

        if column in feature_columns:
            features[column] = 1

    # Source
    source = anime.get("source")

    if source:
        column = f"source_{source}"

        if column in feature_columns:
            features[column] = 1

    # Studio
    studios = anime.get("studios", {}).get("nodes", [])

    if studios:
        studio_names = [
            studio["name"] for studio in studios
        ]

        studio_name = ", ".join(studio_names)
        column = f"studio_{studio_name}"

        if column not in feature_columns:
            column = "studio_Other"

        if column in feature_columns:
            features[column] = 1
    else:
        if "studio_Other" in feature_columns:
            features["studio_Other"] = 1

    # Tags
    for tag in anime.get("tags", []):
        name = tag["name"]

        if name in feature_columns:
            features[name] = 1

    # Relations: reproduce the notebook's original encoding
    relations = [
        edge["relationType"]
        for edge in anime.get("relations", {}).get("edges", [])
        if edge["node"]["type"] == "ANIME"
        and edge["relationType"] in ["PREQUEL", "PARENT"]
    ]

    relation_value = ", ".join(relations)

    if not relation_value:
        relation_value = "NONE"

    column = f"relation_{relation_value}"

    if column in feature_columns:
        features[column] = 1

    return features
