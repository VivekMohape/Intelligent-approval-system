import pandas as pd


def reviews_to_dataframe(marketing, brand, compliance):
    return pd.DataFrame([
        {"Type": "Marketing", **marketing.dict()},
        {"Type": "Brand", **brand.dict()},
        {"Type": "Compliance", **compliance.dict()},
    ])
