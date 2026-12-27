# 🎬 Reel Insights – TMDB Movie Analytics

### An End-to-End Movie Data Analysis & Interactive Dashboard Project

[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas)](https://pandas.pydata.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql)](https://www.postgresql.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Visualization-3F4F75?logo=plotly)](https://plotly.com/)

## 📌 Project Overview

**Reel Insights** is an end-to-end movie industry analytics project built using Python, SQL, PostgreSQL, and Streamlit.

The project explores movie industry data from The Movie Database (TMDB) to understand the relationships between movie budgets, revenues, ratings, popularity, genres, audience engagement, and release trends.

It combines data cleaning, relational database management, SQL analysis, exploratory data analysis (EDA), and interactive visualization into a single analytics application.

The Streamlit dashboard allows users to explore movie data dynamically using filters and visualizations, while the SQL Query Explorer provides answers to business and analytical questions through PostgreSQL.

## 🎯 Project Objectives

- Clean and preprocess raw TMDB movie datasets.
- Organize movie information into relational tables.
- Perform data analysis using Python and Pandas.
- Explore movie industry trends through interactive visualizations.
- Analyze financial performance and audience ratings.
- Use SQL joins, aggregations, subqueries, and filtering for analytical insights.
- Build an interactive Streamlit application for data exploration.
- Develop an end-to-end portfolio project demonstrating Data Analytics skills.

## 🏗️ Project Workflow

```text
Raw TMDB Datasets
        |
        ▼
Data Cleaning & Preprocessing
        |
        ▼
Pandas Data Analysis
        |
        ▼
Cleaned CSV Datasets
        |
        ▼
PostgreSQL Database
        |
        ▼
SQL Analytical Queries
        |
        ▼
Interactive Streamlit Application
        |
        ├── Filters
        ├── Dashboard
        └── Query Explorer
        |
        ▼
Movie Industry Insights
```

## 📂 Dataset Information

The project uses six cleaned relational datasets containing movie information and related entities.

| Dataset | Description |
|---|---|
| Movies | Movie details, budget, revenue, ratings, popularity, runtime, and release date |
| Genres | Movie genre reference information |
| Movie Genres | Relationship between movies and genres |
| Cast | Actor and cast information |
| Crew | Crew members and their roles |
| Movie Keywords | Keywords associated with movies |

### Main Movie Attributes

- Movie ID
- Movie Title
- Original Language
- Release Date
- Runtime
- Budget
- Revenue
- Popularity
- Average Rating
- Vote Count
- Movie Status
- Overview

## 🧹 Data Cleaning & Preprocessing

Data cleaning was performed using Python and Pandas to improve data quality and prepare the datasets for analysis.

### Cleaning Activities

- Identified and removed duplicate records.
- Checked missing values and data inconsistencies.
- Converted release dates into appropriate datetime formats.
- Validated relationships between movies, genres, cast, crew, and keywords.
- Checked for orphan records in relational datasets.
- Prepared cleaned CSV files for PostgreSQL import.
- Organized datasets into a relational structure.

## 🛠️ Technologies Used

| Category | Technology |
|---|---|
| Programming Language | Python |
| Data Manipulation | Pandas |
| Data Visualization | Plotly |
| Web Application | Streamlit |
| Database | PostgreSQL |
| SQL Development | pgAdmin |
| Database Connectivity | SQLAlchemy, Psycopg2 |
| Data Storage | CSV |
| Version Control | Git & GitHub |

## 📊 Streamlit Application Features

The application contains three main sections accessible through sidebar navigation.

### 1. 🔎 Filters

An interactive movie filtering interface that allows users to explore the dataset based on multiple conditions.

**Filter Options**

- Genre
- Original Language
- Minimum Rating
- Minimum Vote Count
- Release Year Range

**Features**

- Dynamic movie filtering
- Number of movies matching the selected conditions
- Average rating of filtered movies
- Filtered movie dataset display
- Download filtered results as CSV

### 2. 📈 Dashboard

An interactive dashboard that visualizes movie industry performance based on the selected filters.

**Key Performance Indicators (KPIs)**

- Total Movies
- Average Rating
- Total Revenue
- Total Budget
- Genres Represented
- Unique Actors

**Visualizations**

- Movies by Genre
- Movies Released Over Time
- Top 10 Movies by Revenue
- Budget vs Revenue
- Correlation Heatmap
- Multivariate Pairplot
- Budget vs Revenue by Genre
- Rating Distribution by Genre
- Average Revenue by Genre and Release Decade

The dashboard enables users to explore relationships between financial performance, audience ratings, genres, and movie release trends.

### 3. 🧾 SQL Query Explorer

The SQL Query Explorer connects to PostgreSQL and executes analytical SQL queries against the movie database.

Users can select a predefined analytical question, view the SQL query, execute it, and download the results.

**10 SQL Analytical Questions**

1. List Action movies released after 2015.
2. Find the top 10 highest-grossing movies with their genres.
3. Calculate average budget and revenue for each genre.
4. Identify the top 10 actors with the most movie appearances.
5. Find directors who directed more than three movies.
6. Identify the top 10 most frequently used keywords.
7. Find movies with above-average budgets but below-average revenue.
8. Identify actors who appeared in movies directed by Christopher Nolan.
9. Find the genre with the highest average rating, considering genres with at least 20 movies.
10. Find the top 10 movies with the most keywords.

**SQL Concepts Demonstrated**

- SELECT and WHERE
- INNER JOIN and LEFT JOIN
- GROUP BY and HAVING
- Aggregate Functions
- Subqueries
- ORDER BY and LIMIT
- DISTINCT
- STRING_AGG
- Date Filtering
- Analytical SQL Queries

## 📁 Project Structure

```text
TMDB_Movie_Analytics/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── movies_cleaned.csv
│   ├── genres_cleaned.csv
│   ├── movie_genres_cleaned.csv
│   ├── cast_cleaned.csv
│   ├── crew_cleaned.csv
│   └── movie_keywords_cleaned.csv
│
└── screenshots/
    └── dashboard.png
```

*Note: The structure above is the recommended layout. Adjust it to match the actual files included in the repository.*

## 🚀 Installation & Setup

### Prerequisites

- Python 3.11 or compatible version
- PostgreSQL
- Git
- Visual Studio Code or another Python IDE

### 1. Clone the Repository

```bash
git clone https://github.com/abdulrahmanraziq/TMDB_Movie_Analytics.git
```

Navigate to the project directory:

```bash
cd TMDB_Movie_Analytics
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Dataset

Place the six cleaned CSV datasets in the configured data folder.

Ensure the file names match the names expected by the application:

```text
movies_cleaned.csv
genres_cleaned.csv
movie_genres_cleaned.csv
cast_cleaned.csv
crew_cleaned.csv
movie_keywords_cleaned.csv
```

### 5. Configure PostgreSQL

Install and start PostgreSQL.

Configure your database credentials securely using environment variables or Streamlit Secrets.

The application uses PostgreSQL database connectivity through SQLAlchemy and Psycopg2.

The SQL Query Explorer provides an option to create the configured database and import the cleaned CSV datasets into PostgreSQL.

### 6. Run the Streamlit Application

```bash
python -m streamlit run app.py
```

Open the local URL provided by Streamlit in your browser.

## 📊 Analytical Insights

This project supports exploration of the following analytical areas:

### Financial Analysis

- Movie budget distribution
- Revenue performance
- Budget and revenue relationships
- Highest-grossing movies

### Genre Analysis

- Movie distribution by genre
- Revenue comparison across genres
- Rating distribution by genre
- Genre performance over release decades

### Audience Analysis

- Average movie ratings
- Vote count and audience engagement
- Popularity relationships
- Rating distribution patterns

### Time-Based Analysis

- Movie release trends
- Movies released across different years
- Revenue trends by release decade

## 🔐 Database Configuration & Security

Database credentials should be stored securely using environment variables or Streamlit Secrets.

Avoid committing database passwords, `.env` files, or `secrets.toml` files to GitHub.

The PostgreSQL database must be available and accessible for the SQL Query Explorer functionality.

## 🔮 Future Enhancements

- Deploy the Streamlit application to Streamlit Community Cloud.
- Integrate a live TMDB API data pipeline.
- Add advanced SQL query functionality.
- Implement movie revenue prediction using Machine Learning.
- Develop movie recommendation features.
- Add additional financial and audience analytics.
- Improve dashboard performance with larger datasets.

## 🎓 Skills Demonstrated

This project demonstrates practical skills in:

- Python Programming
- Pandas Data Cleaning and Data Manipulation
- Exploratory Data Analysis (EDA)
- PostgreSQL Database Management
- SQL Query Development
- Relational Data Analysis
- Data Visualization with Plotly
- Interactive Dashboard Development with Streamlit
- Database Integration using SQLAlchemy
- Data Analytics Project Development
- Git and GitHub Version Control

## 👨‍💻 Author

**Abdul Rahman Raziq**

Data Analytics | Python | SQL | PostgreSQL | Streamlit

GitHub: [abdulrahmanraziq](https://github.com/abdulrahmanraziq)

Project Repository: [TMDB Movie Analytics](https://github.com/abdulrahmanraziq/TMDB_Movie_Analytics)

---

⭐ If you find this project interesting, feel free to star the repository!

*This project is developed for educational and analytical purposes using TMDB movie datasets. It is not an official TMDB application.*
