
import streamlit as st
import joblib
import numpy as np

from anilist_api import search_anime
from preprocessing import prepare_anime_features


# Load saved model
model_data = joblib.load("animescope_model.pkl")

model = model_data["model"]
feature_columns = model_data["feature_columns"]


# Page configuration
st.set_page_config(
    page_title="AnimeScope",
    page_icon="🎌",
    layout="wide"
)

st.title("🎌 AnimeScope")
st.subheader("Anime Popularity Prediction")

st.write(
    "Search for an anime and estimate its popularity "
    "using machine learning."
)


# Search
search = st.text_input("Search for an anime")

if search:
    with st.spinner("Searching AniList..."):
        try:
            results = search_anime(search)

            if not results:
                st.warning("No anime found.")

            else:
                options = {}

                for anime in results:
                    title = (
                        anime["title"]["english"]
                        or anime["title"]["romaji"]
                        or f"Unknown title (ID: {anime['id']})"
                    )

                    options[
                        f"{title} (ID: {anime['id']})"
                    ] = anime

                selected_name = st.selectbox(
                    "Select an anime",
                    options.keys()
                )

                selected = options[selected_name]

                # Anime information
                col1, col2 = st.columns([1, 3])

                with col1:
                    image_url = selected["coverImage"]["large"]

                    if image_url:
                        st.image(image_url, width=180)

                with col2:
                    st.subheader(selected_name)

                    st.write("Status:", selected["status"])

                    st.write(
                        "Release year:",
                        (selected.get("startDate") or {}).get("year")
                    )

                    st.write(
                        "Season year:",
                        selected["seasonYear"]
                    )

                    st.write("Episodes:", selected["episodes"])
                    st.write("Format:", selected["format"])
                    st.write("Source:", selected["source"])
                    st.write("Country:", selected["countryOfOrigin"])

                    st.write(
                        "Genres:",
                        ", ".join(selected["genres"] or [])
                    )

                st.divider()

                # Popularity prediction
                if st.button("Predict Popularity"):

                    features = prepare_anime_features(
                        selected,
                        feature_columns
                    )

                    prediction = model.predict(features)[0]

                    predicted_popularity = max(
                        0,
                        np.expm1(prediction)
                    )

                    st.subheader("Popularity Results")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric(
                            "Predicted Popularity",
                            f"{predicted_popularity:,.0f}"
                        )

                    with col2:
                        actual_popularity = selected.get("popularity")

                        if (
                            selected["status"] == "FINISHED"
                            and actual_popularity is not None
                        ):
                            st.metric(
                                "Actual Popularity",
                                f"{actual_popularity:,}"
                            )
                        else:
                            st.metric(
                                "Actual Popularity",
                                "Unavailable"
                            )

                    # Prediction error
                    if (
                        selected["status"] == "FINISHED"
                        and actual_popularity is not None
                    ):
                        error = abs(
                            predicted_popularity - actual_popularity
                        )

                        st.divider()
                        st.subheader("Prediction Error")

                        col1, col2 = st.columns(2)

                        with col1:
                            st.metric(
                                "Absolute Error",
                                f"{error:,.0f}"
                            )

                        with col2:
                            if actual_popularity > 0:
                                percentage_error = (
                                    error / actual_popularity * 100
                                )

                                st.metric(
                                    "Percentage Error",
                                    f"{percentage_error:.2f}%"
                                )
                            else:
                                st.metric(
                                    "Percentage Error",
                                    "Undefined"
                                )

                    st.caption(
                        "Predictions are estimates from a model trained "
                        "on finished anime. Predictions for other statuses "
                        "may be less reliable. Actual popularity is the "
                        "current value reported by AniList."
                    )

        except Exception as e:
            st.error(f"Something went wrong: {e}")
