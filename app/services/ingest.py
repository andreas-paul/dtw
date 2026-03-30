import pandas as pd

# import numpy as np
import json
from fastapi import UploadFile


def series_to_df(depth: list[float], values: list[float]) -> pd.DataFrame:
    """Convert API input directly to the 2-column DataFrame SedimentDTW expects."""
    df = pd.DataFrame({"depth": depth, "value": values})
    if df["value"].isnull().values.any():
        raise ValueError("Series contains NaN values — remove them before submitting.")
    return df


async def csv_to_df(file: UploadFile) -> pd.DataFrame:
    """Parse uploaded CSV → 2-column DataFrame. First col=depth, second=values."""
    contents = await file.read()
    df = pd.read_csv(pd.io.common.BytesIO(contents))
    df = df.iloc[:, :2]  # Take first two columns only
    df.columns = ["depth", "value"]
    if df["value"].isnull().values.any():
        raise ValueError(f"{file.filename} contains NaN values.")
    return df


async def json_to_df(file: UploadFile) -> pd.DataFrame:
    contents = await file.read()
    data = json.loads(contents)
    return series_to_df(data["depth_m"], data["values"])
