"""Section 6. Check the public input and print descriptive file metadata."""
import hashlib
from pathlib import Path
import pandas as pd
from download_data import fetch, MY_PAPER

ROOT = Path(__file__).resolve().parent
SHA = "08158875811feeac8b4b92604efc1a90f5f2b8181144c2880c0f4fb60743ecd1"
FIELDS = {"Date", "year", "male", "white", "acc", "aged", "bac1", "bac2",
          "Alcohol1", "Alcohol2", "low_score", "recidivism"}


def read_checked():
    path, = fetch(MY_PAPER)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != SHA:
        raise ValueError("Data hash changed. Check the source and the local file before continuing.")
    df = pd.read_stata(path, convert_categoricals=False)
    if set(df.columns) != FIELDS or df.shape != (214558, 12):
        raise ValueError("Unexpected data dimensions or column names.")
    if not df.recidivism.isin([0, 1]).all():
        raise ValueError("Outcome must be binary.")
    return df


def inspect_file():
    df = read_checked()
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    sizes = df.groupby("year").size().rename("stops")
    sizes.index = sizes.index.astype(int)
    sizes.to_csv(out / "stops_by_year.csv")
    text = (f"File SHA-256: {SHA}\nRows: {len(df):,}\nColumns: {df.shape[1]}\n"
            f"Missing cells: {int(df.isna().sum().sum())}\n"
            f"Year range: {sizes.index.min()}–{sizes.index.max()}\n"
            f"Annual counts:\n{sizes.to_string()}\n")
    (out / "input_check.txt").write_text(text, encoding="utf8")
    print(text)


if __name__ == "__main__":
    inspect_file()
