
import requests

API_URL = "https://graphql.anilist.co"


def search_anime(search):
    query = """
    query ($search: String) {
        Page(page: 1, perPage: 10) {
            media(
                search: $search,
                type: ANIME,
                format: TV,
                isAdult: false,
                sort: SEARCH_MATCH
            ) {
                id

                title {
                    romaji
                    english
                }
                popularity
                coverImage {
                    large
                }

                startDate {
                    year
                    month
                }

                season
                seasonYear
                episodes
                duration

                source
                countryOfOrigin

                tags {
                    name
                    isGeneralSpoiler
                }

                relations {
                    edges {
                        relationType
                        node {
                            type
                        }
                    }
                }

                studios(isMain: true) {
                    nodes {
                        name
                    }
                }

                status
                format
                genres
            }
        }
    }
    """

    response = requests.post(
        API_URL,
        json={
            "query": query,
            "variables": {"search": search}
        },
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if "errors" in result:
        raise Exception(result["errors"])

    return result["data"]["Page"]["media"]
