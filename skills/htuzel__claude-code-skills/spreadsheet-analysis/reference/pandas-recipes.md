# Pandas Recipes

## Quick aggregations
```python
df.groupby("region")["revenue"].sum().sort_values(ascending=False)
```

## Pivot summary
```python
pd.pivot_table(
    df,
    index="quarter",
    columns="region",
    values="revenue",
    aggfunc="sum",
    margins=True,
)
```

## Rolling trend
```python
df.sort_values("date").set_index("date")["revenue"].rolling(window=4).mean()
```

## Correlation heatmap prep
```python
numeric_cols = df.select_dtypes("number").columns
df[numeric_cols].corr()
```

