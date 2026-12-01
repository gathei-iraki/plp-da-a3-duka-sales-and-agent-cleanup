"""Reusable cleaning pipeline for the mobile-money agent data."""

import pandas as pd


def clean_agent_data(txns, agents):
    """Clean transactions, left-join agents, and return ``(clean_df, log)``."""
    clean = txns.copy()
    log_rows = []

    duplicate_count = int(clean.duplicated("txn_id").sum())
    clean = clean.drop_duplicates("txn_id", keep="first").copy()
    log_rows.append({"step": "Remove duplicate txn_id", "rows_affected": duplicate_count})

    original_types = clean["txn_type"].copy()
    clean["txn_type"] = clean["txn_type"].astype("string").str.strip().str.title()
    valid_types = clean["txn_type"].isin(["Deposit", "Withdrawal"])
    invalid_types = int((~valid_types).sum())
    if invalid_types:
        clean = clean.loc[valid_types].copy()
    changed_types = int((original_types.loc[clean.index].astype("string") != clean["txn_type"]).sum())
    log_rows.append({"step": "Standardise txn_type", "rows_affected": changed_types})
    log_rows.append({"step": "Remove invalid txn_type", "rows_affected": invalid_types})

    clean["amount"] = pd.to_numeric(clean["amount"], errors="coerce")
    clean["amount_imputed"] = clean["amount"].isna()
    missing_amounts = int(clean["amount_imputed"].sum())
    medians = clean.groupby("txn_type")["amount"].transform("median")
    clean["amount"] = clean["amount"].fillna(medians)
    log_rows.append({"step": "Impute amount with transaction-type median", "rows_affected": missing_amounts})

    parsed_dates = pd.to_datetime(clean["txn_date"], format="mixed", errors="coerce")
    invalid_dates = int(parsed_dates.isna().sum())
    if invalid_dates:
        clean = clean.loc[parsed_dates.notna()].copy()
        parsed_dates = parsed_dates.loc[parsed_dates.notna()]
    clean["txn_date"] = parsed_dates
    log_rows.append({"step": "Parse txn_date and remove unparseable dates", "rows_affected": invalid_dates})

    q1, q3 = clean["amount"].quantile([0.25, 0.75])
    iqr = q3 - q1
    clean["is_outlier"] = (clean["amount"] < q1 - 1.5 * iqr) | (clean["amount"] > q3 + 1.5 * iqr)
    log_rows.append({"step": "Flag amount outliers using 1.5 x IQR", "rows_affected": int(clean["is_outlier"].sum())})

    agent_register = agents.copy()
    agent_register["onboarded"] = pd.to_datetime(agent_register["onboarded"], errors="coerce")
    before_merge = len(clean)
    clean = clean.merge(agent_register, on="agent_id", how="left", validate="many_to_one")
    if len(clean) != before_merge:
        raise RuntimeError("The agent merge changed the transaction row count")
    unknown_agents = int(clean["county"].isna().sum())
    clean["county"] = clean["county"].fillna("Unknown")
    log_rows.append({"step": "Label transactions with unknown agents", "rows_affected": unknown_agents})

    clean = clean.sort_values(["txn_date", "txn_id"]).reset_index(drop=True)
    return clean, pd.DataFrame(log_rows)
