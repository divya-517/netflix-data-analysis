import os
import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = "netflix_titles.csv"
FIG_DIR = "figures"

def ensure_figures_folder():
    os.makedirs(FIG_DIR, exist_ok=True)

def load_data(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Could not find '{path}'. Make sure netflix_titles.csv is in the same folder as analysis.py."
        )
    return pd.read_csv(path)

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Clean and parse date_added
    if "date_added" in df.columns:
        df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

    # Fill missing text columns to avoid errors in splitting
    for col in ["listed_in", "country", "type"]:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)

    # Ensure release_year is numeric
    if "release_year" in df.columns:
        df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")

    return df

def save_bar_chart(labels, values, title, xlabel, ylabel, filename):
    plt.figure()
    plt.bar(labels, values)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, filename), dpi=200)
    plt.close()

def save_line_chart(x, y, title, xlabel, ylabel, filename, rotate_xticks=False):
    plt.figure(figsize=(10, 4))
    plt.plot(x, y)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    if rotate_xticks:
        plt.xticks(rotation=70)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, filename), dpi=200)
    plt.close()

def main():
    ensure_figures_folder()

    df = load_data(DATA_PATH)
    df = clean_data(df)

    print("=== Netflix Dataset Quick Insights ===")
    print("Total titles:", len(df))

    # 1) Movies vs TV Shows
    if "type" in df.columns:
        type_counts = df["type"].value_counts()
        save_bar_chart(
            labels=type_counts.index,
            values=type_counts.values,
            title="Movies vs TV Shows on Netflix",
            xlabel="Type",
            ylabel="Count",
            filename="type_distribution.png",
        )

    # 2) Top Genres
    genres = df["listed_in"].str.split(",").explode().str.strip()
    genres = genres[genres != ""]
    top_genres = genres.value_counts().head(10)

    plt.figure(figsize=(10, 4))
    top_genres.plot(kind="bar")
    plt.title("Top 10 Genres on Netflix")
    plt.xlabel("Genre")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "top_genres.png"), dpi=200)
    plt.close()

    # 3) Titles added over time (monthly)
    if "date_added" in df.columns:
        temp = df.dropna(subset=["date_added"]).copy()
        temp["year_month"] = temp["date_added"].dt.to_period("M").astype(str)
        monthly = temp["year_month"].value_counts().sort_index()

        save_line_chart(
            x=monthly.index,
            y=monthly.values,
            title="Titles Added Over Time (Monthly)",
            xlabel="Year-Month",
            ylabel="Titles Added",
            filename="titles_over_time.png",
            rotate_xticks=True,
        )

    # 4) Top Countries
    countries = df["country"].str.split(",").explode().str.strip()
    countries = countries[countries != ""]
    top_countries = countries.value_counts().head(10)

    plt.figure(figsize=(10, 4))
    top_countries.plot(kind="bar")
    plt.title("Top 10 Countries Producing Netflix Content")
    plt.xlabel("Country")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "top_countries.png"), dpi=200)
    plt.close()

    # 5) Releases per year
    if "release_year" in df.columns:
        release_counts = df["release_year"].dropna().astype(int).value_counts().sort_index()
        save_line_chart(
            x=release_counts.index,
            y=release_counts.values,
            title="Content Released Per Year",
            xlabel="Year",
            ylabel="Number of Titles",
            filename="releases_per_year.png",
        )

    # Print 2–3 highlight insights
    if len(top_genres) > 0:
        print("Most common genre:", top_genres.index[0])
    if len(top_countries) > 0:
        print("Top producing country:", top_countries.index[0])

    print("\n✅ Analysis complete. Charts saved in the figures folder:")
    print(" - figures/type_distribution.png")
    print(" - figures/top_genres.png")
    print(" - figures/titles_over_time.png")
    print(" - figures/top_countries.png")
    print(" - figures/releases_per_year.png")

if __name__ == "__main__":
    main()