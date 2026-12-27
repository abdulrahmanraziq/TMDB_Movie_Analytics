# app.py
# Reel Insights - TMDB Movie EDA
# Install:
# python -m pip install streamlit pandas plotly sqlalchemy psycopg2-binary
#
# Run:
# python -m streamlit run app.py

import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import os
import psycopg2
from psycopg2 import sql



folder = r"C:\Users\91984\Downloads\cleaned_data"

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Reel Insights",
    page_icon="🎬",
    layout="wide"
)

# =========================================================
# =========================================================
# APP NAVIGATION
# =========================================================

st.sidebar.title("🎬 Reel Insights")
st.sidebar.caption("TMDB Movie Industry Analysis")

# Button-based sidebar navigation (no radio buttons)
if "current_page" not in st.session_state:
    st.session_state.current_page = "Filters"

navigation_items = [
    ("Filters", "🔎  Filters"),
    ("Dashboard", "📊  Dashboard"),
    ("Query Explorer", "🧾  Query Explorer"),
]

for page_name, button_label in navigation_items:

    is_active = st.session_state.current_page == page_name

    if st.sidebar.button(
        button_label,
        key=f"nav_{page_name}",
        use_container_width=True,
        type="primary" if is_active else "secondary"
    ):
        st.session_state.current_page = page_name
        st.rerun()

page = st.session_state.current_page

st.sidebar.markdown("---")
st.sidebar.subheader("Local CSV Data")


# =========================================================
# LOAD CLEANED CSV FILES FROM DOWNLOADS
# =========================================================

folder = r"C:\\Users\\91984\\Downloads\\cleaned_data"

@st.cache_data
def load_csv_data(folder_path):
    """Load all six cleaned TMDB CSV files from the local folder."""
    required_files = {
        "movies": "movies_cleaned.csv",
        "genres": "genres_cleaned.csv",
        "movie_genres": "movie_genres_cleaned.csv",
        "cast_df": "cast_cleaned.csv",
        "crew_df": "crew_cleaned.csv",
        "movie_keywords": "movie_keywords_cleaned.csv",
    }

    loaded = {}
    missing_files = []

    for key, filename in required_files.items():
        file_path = os.path.join(folder_path, filename)
        if not os.path.isfile(file_path):
            missing_files.append(file_path)
        else:
            loaded[key] = pd.read_csv(file_path)

    if missing_files:
        raise FileNotFoundError(
            "Could not find these CSV files:\\n" + "\\n".join(missing_files)
        )

    return loaded


try:
    data = load_csv_data(folder)

    movies = data["movies"]
    genres = data["genres"]
    movie_genres = data["movie_genres"]
    cast_df = data["cast_df"]
    crew_df = data["crew_df"]
    movie_keywords = data["movie_keywords"]

    st.sidebar.success("Six cleaned CSV files loaded")

    with st.sidebar.expander("Loaded data row counts"):
        st.write(f"Movies: {len(movies):,}")
        st.write(f"Genres: {len(genres):,}")
        st.write(f"Movie genres: {len(movie_genres):,}")
        st.write(f"Cast: {len(cast_df):,}")
        st.write(f"Crew: {len(crew_df):,}")
        st.write(f"Movie keywords: {len(movie_keywords):,}")

except Exception as e:
    st.error("Unable to load cleaned CSV files from your Downloads folder.")
    st.error(f"Folder: {folder}")
    st.exception(e)
    st.stop()


# =========================================================
# POSTGRESQL CONFIGURATION AND DATABASE INITIALIZATION
# =========================================================

def get_db_config():
    """Read database settings from Streamlit secrets, or use local fallback."""
    try:
        db = st.secrets["database"]
        return {
            "host": db["host"],
            "port": str(db.get("port", "5432")),
            "name": db["name"],
            "user": db["user"],
            "password": db["password"],
        }
    except Exception:
        # Replace YOUR_POSTGRES_PASSWORD with your local PostgreSQL password.
        return {
            "host": "localhost",
            "port": "5432",
            "name": "SQLAnalysis",
            "user": "postgres",
            "password": "Eeeboys1234",
        }


@st.cache_resource
def get_engine():
    db = get_db_config()
    password = quote_plus(db["password"])
    connection_string = (
        f"postgresql+psycopg2://{db['user']}:{password}"
        f"@{db['host']}:{db['port']}/{db['name']}"
    )
    return create_engine(connection_string, pool_pre_ping=True)


def initialize_database_and_import_csv():
    """
    Create the configured PostgreSQL database if needed, then load all
    six cleaned CSV DataFrames into PostgreSQL tables.
    """
    db = get_db_config()

    # Connect to the PostgreSQL maintenance database to create target DB.
    admin_connection = psycopg2.connect(
        host=db["host"],
        port=db["port"],
        dbname="postgres",
        user=db["user"],
        password=db["password"],
    )
    admin_connection.autocommit = True

    try:
        with admin_connection.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (db["name"],)
            )
            database_exists = cursor.fetchone() is not None

            if not database_exists:
                cursor.execute(
                    sql.SQL("CREATE DATABASE {}").format(
                        sql.Identifier(db["name"])
                    )
                )
                st.success(f"PostgreSQL database '{db['name']}' created.")
            else:
                st.info(f"Database '{db['name']}' already exists.")
    finally:
        admin_connection.close()

    # Map the six in-memory cleaned DataFrames to SQL table names.
    tables = {
        "movies": movies,
        "genres": genres,
        "movie_genres": movie_genres,
        "cast": cast_df,
        "crew": crew_df,
        "movie_keywords": movie_keywords,
    }

    engine = get_engine()
    with engine.begin() as connection:
        for table_name, dataframe in tables.items():
            dataframe.to_sql(
                name=table_name,
                con=connection,
                schema="public",
                if_exists="replace",
                index=False,
                chunksize=1000,
                method="multi",
            )

    st.success("All six cleaned CSV datasets imported into PostgreSQL!")
    st.write({
        table_name: f"{len(dataframe):,} rows"
        for table_name, dataframe in tables.items()
    })


# COLUMN DETECTION
# =========================================================

def find_col(df, candidates, required=True):

    lookup = {
        column.lower(): column
        for column in df.columns
    }

    for candidate in candidates:

        if candidate.lower() in lookup:
            return lookup[candidate.lower()]

    if required:
        st.error(
            f"Expected column from {candidates}. "
            f"Available columns: {list(df.columns)}"
        )
        st.stop()

    return None


# Movies table

movie_id = find_col(
    movies,
    ["movie_id", "id"]
)

title_col = find_col(
    movies,
    ["title", "movie_title", "name"]
)

release_col = find_col(
    movies,
    ["release_date", "released"]
)

budget_col = find_col(
    movies,
    ["budget"]
)

revenue_col = find_col(
    movies,
    ["revenue"]
)

rating_col = find_col(
    movies,
    ["vote_average", "rating"]
)

vote_count_col = find_col(
    movies,
    ["vote_count"],
    required=False
)

runtime_col = find_col(
    movies,
    ["runtime"],
    required=False
)

language_col = find_col(
    movies,
    ["original_language", "language"],
    required=False
)

popularity_col = find_col(
    movies,
    ["popularity"],
    required=False
)


# Genres table

genre_id_g = find_col(
    genres,
    ["genre_id", "id"]
)

genre_name_g = find_col(
    genres,
    ["genre_name", "name", "genres"]
)


# Movie genres table

genre_id_mg = find_col(
    movie_genres,
    ["genre_id"]
)

movie_id_mg = find_col(
    movie_genres,
    ["movie_id"]
)


# Cast table

cast_movie_id = find_col(
    cast_df,
    ["movie_id"]
)

actor_col = find_col(
    cast_df,
    ["actor_name", "name", "cast_name", "person_name"]
)


# Crew table

crew_movie_id = find_col(
    crew_df,
    ["movie_id"]
)

crew_name_col = find_col(
    crew_df,
    ["person_name", "name", "crew_name"]
)

crew_job_col = find_col(
    crew_df,
    ["job", "role"],
    required=False
)


# Movie keywords table

mk_movie_id = find_col(
    movie_keywords,
    ["movie_id"]
)

keyword_col = find_col(
    movie_keywords,
    ["keyword_name", "keyword", "name"],
    required=False
)

keyword_id_col = find_col(
    movie_keywords,
    ["keyword_id"],
    required=False
)


# =========================================================
# DATA TYPE CONVERSION
# =========================================================

movies[release_col] = pd.to_datetime(
    movies[release_col],
    errors="coerce"
)

movies[budget_col] = pd.to_numeric(
    movies[budget_col],
    errors="coerce"
)

movies[revenue_col] = pd.to_numeric(
    movies[revenue_col],
    errors="coerce"
)

movies[rating_col] = pd.to_numeric(
    movies[rating_col],
    errors="coerce"
)

if vote_count_col:

    movies[vote_count_col] = pd.to_numeric(
        movies[vote_count_col],
        errors="coerce"
    )

if popularity_col:

    movies[popularity_col] = pd.to_numeric(
        movies[popularity_col],
        errors="coerce"
    )

if runtime_col:

    movies[runtime_col] = pd.to_numeric(
        movies[runtime_col],
        errors="coerce"
    )


# =========================================================
# =========================================================
# FILTER CONTROLS - SHOWN IN FILTERS AND DASHBOARD MAIN PAGE
# =========================================================

all_genres = sorted(genres[genre_name_g].dropna().astype(str).unique())

all_languages = ["All"]
if language_col:
    all_languages += sorted(movies[language_col].dropna().astype(str).unique())

if vote_count_col and movies[vote_count_col].notna().any():
    max_votes = max(0, int(movies[vote_count_col].max()))
else:
    max_votes = 1000

year_series = movies[release_col].dropna().dt.year
if not year_series.empty:
    min_year = int(year_series.min())
    max_year = int(year_series.max())
else:
    min_year, max_year = 1900, 2026

selected_genres = []
selected_language = "All"
min_rating = 0.0
min_votes = 0
selected_years = (min_year, max_year)

if page in ["Filters", "Dashboard"]:
    if page == "Filters":
        st.title("🎞️ Filter Movies")
        st.caption("Choose options below to filter the movie dataset.")
    else:
        st.title("📊 Reel Insights Dashboard")
        st.caption("Use the same filters to explore dashboard visualizations.")

    filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

    with filter_col1:
        selected_genres = st.multiselect(
            "Genre", all_genres, placeholder="Choose options",
            key="shared_genre_filter"
        )

    with filter_col2:
        selected_language = st.selectbox(
            "Language", all_languages, key="shared_language_filter"
        )

    with filter_col3:
        min_rating = st.slider(
            "Minimum rating", min_value=0.0, max_value=10.0,
            value=0.0, step=0.1, key="shared_rating_filter"
        )

    with filter_col4:
        min_votes = st.slider(
            "Minimum vote count", min_value=0, max_value=max_votes,
            value=0, step=max(1, min(10, max_votes or 1)),
            key="shared_votes_filter"
        )

    if not year_series.empty:
        selected_years = st.slider(
            "Release year range", min_value=min_year, max_value=max_year,
            value=(min_year, max_year), key="shared_year_filter"
        )

    st.markdown("---")

# APPLY FILTERS
# =========================================================

filtered = movies.copy()


# Genre filtering

if selected_genres:

    selected_genre_ids = genres.loc[
        genres[genre_name_g].astype(str).isin(selected_genres),
        genre_id_g
    ]

    matching_movie_ids = movie_genres.loc[
        movie_genres[genre_id_mg].isin(selected_genre_ids),
        movie_id_mg
    ].unique()

    filtered = filtered[
        filtered[movie_id].isin(matching_movie_ids)
    ]


# Language filtering

if language_col and selected_language != "All":

    filtered = filtered[
        filtered[language_col].astype(str) == selected_language
    ]


# Rating filtering

filtered = filtered[
    filtered[rating_col].fillna(0) >= min_rating
]


# Vote count filtering

if vote_count_col:

    filtered = filtered[
        filtered[vote_count_col].fillna(0) >= min_votes
    ]


# Release year filtering

if selected_years:

    filtered = filtered[
        filtered[release_col].dt.year.between(
            selected_years[0],
            selected_years[1]
        )
    ]


# =========================================================
# FILTERS PAGE
# =========================================================

if page == "Filters":

    col1, col2 = st.columns(2)

    col1.metric(
        "Movies Matching Filters",
        f"{len(filtered):,}"
    )

    col2.metric(
        "Average Rating",
        f"{filtered[rating_col].mean():.2f}"
        if not filtered.empty
        else "N/A"
    )

    st.subheader("Filtered Movie Dataset")

    st.dataframe(
        filtered,
        use_container_width=True,
        height=550
    )

    st.download_button(
        label="Download Filtered Movies CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_movies.csv",
        mime="text/csv"
    )


# =========================================================
# DASHBOARD PAGE
# =========================================================

elif page == "Dashboard":

    if filtered.empty:
        st.warning("No movies match the selected filters.")
        st.stop()

    # KPIs
    total_movies = len(filtered)
    average_rating = filtered[rating_col].mean()
    total_revenue = filtered[revenue_col].sum()
    total_budget = filtered[budget_col].sum()

    filtered_mg = movie_genres[movie_genres[movie_id_mg].isin(filtered[movie_id])]
    genre_data = filtered_mg.merge(genres, left_on=genre_id_mg, right_on=genre_id_g)

    genres_represented = genre_data[genre_name_g].nunique()
    total_actors = cast_df.loc[cast_df[cast_movie_id].isin(filtered[movie_id]), actor_col].nunique()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Movies", f"{total_movies:,}")
    c2.metric("Average Rating", f"{average_rating:.2f}" if pd.notna(average_rating) else "N/A")
    c3.metric("Total Revenue", f"${total_revenue:,.0f}")
    c4.metric("Total Budget", f"${total_budget:,.0f}")

    c5, c6 = st.columns(2)
    c5.metric("Genres Represented", f"{genres_represented:,}")
    c6.metric("Unique Actors", f"{total_actors:,}")

    # Movies by genre
    st.subheader("Movies by Genre")
    genre_counts = genre_data[genre_name_g].value_counts().rename_axis("Genre").reset_index(name="Movie Count")
    if not genre_counts.empty:
        st.plotly_chart(px.bar(genre_counts, x="Genre", y="Movie Count", color="Movie Count",
                               title="Number of Movies by Genre"), use_container_width=True)

    # Release trend
    st.subheader("Movies Released Over Time")
    year_data = filtered.dropna(subset=[release_col]).copy()
    year_data["Release Year"] = year_data[release_col].dt.year
    year_counts = year_data.groupby("Release Year")[movie_id].nunique().reset_index(name="Movie Count")
    if not year_counts.empty:
        st.plotly_chart(px.line(year_counts, x="Release Year", y="Movie Count", markers=True,
                                title="Movie Release Trend"), use_container_width=True)

    # Top revenue
    st.subheader("Top 10 Movies by Revenue")
    top_revenue = filtered.nlargest(10, revenue_col)[[title_col, revenue_col]]
    if not top_revenue.empty:
        st.plotly_chart(px.bar(top_revenue, x=revenue_col, y=title_col, orientation="h",
                               title="Highest Revenue Movies"), use_container_width=True)

    # Budget and revenue relationship
    st.subheader("Budget vs Revenue")
    plot_data = filtered.dropna(subset=[budget_col, revenue_col]).copy()
    if not plot_data.empty:
        fig = px.scatter(plot_data, x=budget_col, y=revenue_col, hover_name=title_col,
                         color=rating_col, title="Budget vs Revenue Colored by Rating")
        st.plotly_chart(fig, use_container_width=True)

    # Correlation heatmap
    st.subheader("Correlation Heatmap")
    numeric_cols = [c for c in [budget_col, revenue_col, rating_col, popularity_col,
                                vote_count_col, runtime_col] if c and c in filtered.columns]
    corr_data = filtered[numeric_cols].apply(pd.to_numeric, errors="coerce").corr()
    if len(numeric_cols) >= 2 and not corr_data.empty:
        fig = px.imshow(corr_data, text_auto=".2f", color_continuous_scale="RdBu_r",
                        zmin=-1, zmax=1, title="Correlation Between Movie Attributes")
        st.plotly_chart(fig, use_container_width=True)

    # Pairwise feature relationships
    st.subheader("Multivariate Pairplot")
    pair_cols = [c for c in [budget_col, revenue_col, rating_col, popularity_col] if c and c in filtered.columns]
    pair_data = filtered[pair_cols].apply(pd.to_numeric, errors="coerce").dropna()
    if len(pair_cols) >= 2 and len(pair_data) > 1:
        if len(pair_data) > 600:
            pair_data = pair_data.sample(600, random_state=42)
        fig = px.scatter_matrix(pair_data, dimensions=pair_cols, title="Pairwise Movie Feature Relationships")
        st.plotly_chart(fig, use_container_width=True)

    # Budget/revenue by genre and vote count bubble size
    st.subheader("Budget vs Revenue by Genre")
    scatter_genre = genre_data.merge(filtered, left_on=movie_id_mg, right_on=movie_id, suffixes=("_genre", ""))
    scatter_genre = scatter_genre.dropna(subset=[budget_col, revenue_col])
    if not scatter_genre.empty:
        kwargs = {"x": budget_col, "y": revenue_col, "color": genre_name_g,
                  "hover_name": title_col, "title": "Budget vs Revenue Colored by Genre"}
        if vote_count_col and vote_count_col in scatter_genre.columns:
            kwargs["size"] = vote_count_col
        fig = px.scatter(scatter_genre, **kwargs)
        st.plotly_chart(fig, use_container_width=True)

    # Rating distribution by genre
    st.subheader("Rating Distribution by Genre")
    rating_genre = genre_data.merge(filtered[[movie_id, rating_col]], left_on=movie_id_mg, right_on=movie_id)
    top_genres = rating_genre[genre_name_g].value_counts().head(8).index
    rating_genre = rating_genre[rating_genre[genre_name_g].isin(top_genres)]
    if not rating_genre.empty:
        fig = px.histogram(rating_genre, x=rating_col, facet_col=genre_name_g, facet_col_wrap=4,
                           title="TMDB Rating Distribution by Genre")
        st.plotly_chart(fig, use_container_width=True)

    # Revenue by genre and decade heatmap
    st.subheader("Average Revenue by Genre and Release Decade")
    decade_movies = filtered.dropna(subset=[release_col, revenue_col]).copy()
    decade_movies["Release Decade"] = (decade_movies[release_col].dt.year // 10) * 10
    decade_genre = genre_data.merge(decade_movies[[movie_id, revenue_col, "Release Decade"]],
                                    left_on=movie_id_mg, right_on=movie_id)
    pivot = decade_genre.pivot_table(index=genre_name_g, columns="Release Decade",
                                     values=revenue_col, aggfunc="mean")
    if not pivot.empty:
        fig = px.imshow(pivot, text_auto=".2s", aspect="auto", color_continuous_scale="Viridis",
                        title="Average Revenue by Genre and Release Decade")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Filtered Movie Dataset")
    st.dataframe(filtered, use_container_width=True, height=450)
    st.download_button("Download Dashboard Filtered CSV",
                       filtered.to_csv(index=False).encode("utf-8"),
                       file_name="dashboard_filtered_movies.csv", mime="text/csv")


# SQL QUERY EXPLORER
# =========================================================

elif page == "Query Explorer":

    st.title("🔎 SQL Query Explorer")

    st.caption(
        "Choose a SQL analysis question. Query Explorer runs against your PostgreSQL database; Filters and Dashboard use the local CSV files."
    )

    st.warning(
        "Database setup imports the six cleaned CSV files and replaces the corresponding tables if they already exist."
    )

    if st.button("🛠 Create PostgreSQL Database & Import CSV Data", type="primary"):
        try:
            with st.spinner("Creating database and importing CSV files..."):
                initialize_database_and_import_csv()
        except Exception as e:
            st.error("Database creation or CSV import failed.")
            st.exception(e)
            st.info(
                "Check that PostgreSQL is running, your password is correct, "
                "and your user has permission to create databases."
            )


    # -----------------------------------------------------
    # 10 SQL questions
    # -----------------------------------------------------

    questions = [

        "1. List Action movies released after 2015.",

        "2. Top 10 highest-grossing movies with their genres.",

        "3. Average budget and revenue for each genre.",

        "4. Top 10 actors with the most movie appearances.",

        "5. Directors who directed more than 3 movies.",

        "6. Top 10 most frequently used keywords.",

        "7. Movies with above-average budget but below-average revenue.",

        "8. Actors who appeared in movies directed by Christopher Nolan.",

        "9. Genre with the highest average rating, with at least 20 movies.",

        "10. Top 10 movies with the most keywords."
    ]


    selected_question = st.selectbox(
        "Select SQL Question",
        questions
    )

    question_number = questions.index(
        selected_question
    ) + 1


    # -----------------------------------------------------
    # SQL queries
    # -----------------------------------------------------

    sql_queries = {

        1: f"""
            SELECT
                m.{title_col} AS title,
                m.{release_col} AS release_date
            FROM movies m
            JOIN movie_genres mg
                ON m.{movie_id} = mg.{movie_id_mg}
            JOIN genres g
                ON mg.{genre_id_mg} = g.{genre_id_g}
            WHERE g.{genre_name_g} ILIKE 'Action'
                AND m.{release_col} >= DATE '2016-01-01'
            ORDER BY m.{release_col};
        """,

        2: f"""
            SELECT
                m.{title_col} AS title,
                m.{revenue_col} AS revenue,
                STRING_AGG(
                    DISTINCT g.{genre_name_g},
                    ', '
                    ORDER BY g.{genre_name_g}
                ) AS genres
            FROM movies m
            LEFT JOIN movie_genres mg
                ON m.{movie_id} = mg.{movie_id_mg}
            LEFT JOIN genres g
                ON mg.{genre_id_mg} = g.{genre_id_g}
            GROUP BY
                m.{movie_id},
                m.{title_col},
                m.{revenue_col}
            ORDER BY m.{revenue_col} DESC NULLS LAST
            LIMIT 10;
        """,

        3: f"""
            SELECT
                g.{genre_name_g} AS genre,
                AVG(m.{budget_col}) AS average_budget,
                AVG(m.{revenue_col}) AS average_revenue
            FROM movies m
            JOIN movie_genres mg
                ON m.{movie_id} = mg.{movie_id_mg}
            JOIN genres g
                ON mg.{genre_id_mg} = g.{genre_id_g}
            GROUP BY g.{genre_name_g}
            ORDER BY average_revenue DESC;
        """,

        4: f"""
            SELECT
                {actor_col} AS actor,
                COUNT(DISTINCT {cast_movie_id}) AS movie_count
            FROM cast
            GROUP BY {actor_col}
            ORDER BY movie_count DESC
            LIMIT 10;
        """,

        5: f"""
            SELECT
                {crew_name_col} AS director,
                COUNT(DISTINCT {crew_movie_id}) AS movie_count
            FROM crew
            WHERE {crew_job_col or 'job'} ILIKE 'Director'
            GROUP BY {crew_name_col}
            HAVING COUNT(DISTINCT {crew_movie_id}) > 3
            ORDER BY movie_count DESC;
        """,

        6: f"""
            SELECT
                {keyword_col or 'keyword_name'} AS keyword,
                COUNT(*) AS usage_count
            FROM movie_keywords
            GROUP BY {keyword_col or 'keyword_name'}
            ORDER BY usage_count DESC
            LIMIT 10;
        """,

        7: f"""
            SELECT
                {title_col} AS title,
                {budget_col} AS budget,
                {revenue_col} AS revenue
            FROM movies
            WHERE {budget_col} >
                (SELECT AVG({budget_col}) FROM movies)
            AND {revenue_col} <
                (SELECT AVG({revenue_col}) FROM movies)
            ORDER BY {budget_col} DESC;
        """,

        8: f"""
            SELECT DISTINCT
                c.{actor_col} AS actor
            FROM cast c
            JOIN crew d
                ON c.{cast_movie_id} = d.{crew_movie_id}
            WHERE d.{crew_name_col}
                ILIKE '%Christopher Nolan%'
            AND {crew_job_col or 'job'} ILIKE 'Director'
            ORDER BY actor;
        """,

        9: f"""
            SELECT
                g.{genre_name_g} AS genre,
                AVG(m.{rating_col}) AS average_rating,
                COUNT(DISTINCT m.{movie_id}) AS movie_count
            FROM movies m
            JOIN movie_genres mg
                ON m.{movie_id} = mg.{movie_id_mg}
            JOIN genres g
                ON mg.{genre_id_mg} = g.{genre_id_g}
            GROUP BY g.{genre_name_g}
            HAVING COUNT(DISTINCT m.{movie_id}) >= 20
            ORDER BY average_rating DESC
            LIMIT 1;
        """,

        10: f"""
            SELECT
                m.{title_col} AS title,
                COUNT(mk.{mk_movie_id}) AS keyword_count
            FROM movies m
            JOIN movie_keywords mk
                ON m.{movie_id} = mk.{mk_movie_id}
            GROUP BY
                m.{movie_id},
                m.{title_col}
            ORDER BY keyword_count DESC
            LIMIT 10;
        """
    }


    # -----------------------------------------------------
    # Display question
    # -----------------------------------------------------

    st.markdown("### Selected Question")

    st.write(selected_question)


    # -----------------------------------------------------
    # Display SQL
    # -----------------------------------------------------

    with st.expander("View SQL Query"):

        st.code(
            sql_queries[question_number],
            language="sql"
        )


    # -----------------------------------------------------
    # Execute SQL
    # -----------------------------------------------------

    if st.button(
        "▶ Run SQL Query",
        type="primary"
    ):

        try:

            result = pd.read_sql(
                text(sql_queries[question_number]),
                get_engine()
            )

            st.success(
                f"Query completed. Rows returned: {len(result):,}"
            )

            st.subheader("Query Result")

            st.dataframe(
                result,
                use_container_width=True,
                height=550
            )

            st.download_button(
                label="Download Query Result CSV",
                data=result.to_csv(index=False).encode("utf-8"),
                file_name=f"query_{question_number}_result.csv",
                mime="text/csv"
            )

        except Exception as e:

            st.error("SQL query failed.")

            st.exception(e)

            st.info(
                "Check your PostgreSQL column names and SQL query."
            )