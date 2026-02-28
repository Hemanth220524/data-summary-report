import pandas as pd
import matplotlib.pyplot as plt


def generate_summary(file):
    df = pd.read_csv(file.name)

    total_rows = len(df)
    total_columns = len(df.columns)

    missing_values = df.isnull().sum().reset_index()
    missing_values.columns = ["Column", "Missing Count"]

    numeric_summary = df.describe().reset_index()

    top5 = df.head()

    correlation = df.select_dtypes(include="number").corr().reset_index()

    numeric_columns = list(df.select_dtypes(include="number").columns)
    categorical_columns = list(df.select_dtypes(include="object").columns)

    all_columns = numeric_columns + categorical_columns

    return (
        df,
        total_rows,
        total_columns,
        missing_values,
        numeric_summary,
        top5,
        correlation,
        all_columns,
    )


def generate_bar_chart(df, column):
    try:
        plt.figure(figsize=(6, 4))

        if df[column].dtype == "object":
            data = df[column].value_counts()
            data.plot(kind="bar")
        else:
            df[column].plot(kind="bar")

        plt.title(f"{column} - Bar Chart")
        plt.tight_layout()

        path = "bar_chart.png"
        plt.savefig(path)
        plt.close()

        return path

    except Exception as e:
        print("Bar Chart Error:", e)
        return None


def generate_pie_chart(df, column):
    try:
        plt.figure(figsize=(6, 4))

        if df[column].dtype == "object":
            data = df[column].value_counts()
        else:
            # Convert numeric into 5 bins
            data = pd.cut(df[column], bins=5).value_counts()

        if len(data) == 0:
            return None

        data.plot(kind="pie", autopct="%1.1f%%")
        plt.title(f"{column} - Pie Chart")
        plt.ylabel("")
        plt.tight_layout()

        path = "pie_chart.png"
        plt.savefig(path)
        plt.close()

        return path

    except Exception as e:
        print("Pie Chart Error:", e)
        return None


def export_excel(df, stats, corr):
    file_path = "summary_report.xlsx"

    with pd.ExcelWriter(file_path) as writer:
        df.to_excel(writer, sheet_name="Data", index=False)
        stats.to_excel(writer, sheet_name="Statistics", index=False)
        corr.to_excel(writer, sheet_name="Correlation", index=False)

    return file_path