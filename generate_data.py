"""Generate the two reproducible datasets used by this assignment."""

import numpy as np
import pandas as pd


def generate_duka_sales() -> None:
    """Generate 1,000 Duka Electronics orders using the required seed."""
    rng = np.random.default_rng(2026)
    n = 1_000
    branches = np.array(["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"])
    branch_probabilities = [0.31, 0.22, 0.17, 0.16, 0.14]
    products = np.array(["Laptop", "Smartphone", "Television", "Refrigerator", "Microwave", "Headphones"])
    prices = np.array([65_000, 32_000, 45_000, 55_000, 18_000, 6_500])
    product_probabilities = [0.14, 0.24, 0.16, 0.12, 0.16, 0.18]
    product_index = rng.choice(len(products), n, p=product_probabilities)
    branch = rng.choice(branches, n, p=branch_probabilities)
    sales = pd.DataFrame(
        {
            "order_id": [f"ORD{i:04d}" for i in range(1, n + 1)],
            "order_date": pd.to_datetime("2026-01-01")
            + pd.to_timedelta(rng.integers(0, 181, n), unit="D"),
            "branch": branch,
            "region": pd.Series(branch).map(
                {
                    "Nairobi": "Capital",
                    "Mombasa": "Coast",
                    "Kisumu": "West",
                    "Nakuru": "Rift Valley",
                    "Eldoret": "Rift Valley",
                }
            ),
            "channel": rng.choice(["Online", "In-store"], n, p=[0.38, 0.62]),
            "product": products[product_index],
            "unit_price": prices[product_index],
            "quantity": rng.integers(1, 5, n),
        }
    )
    sales["order_date"] = sales["order_date"].dt.strftime("%Y-%m-%d")
    sales.to_csv("duka_sales.csv", index=False)


def generate_agent_network() -> None:
    """Generate the deliberately unreliable agent extracts using the required seed."""
    rng = np.random.default_rng(44)
    n = 600
    agents = pd.DataFrame({
        "agent_id": [f"AG{i:03d}" for i in range(1, 21)],
        "county": rng.choice(["Nairobi", "Kiambu", "Nakuru", "Mombasa", "Kisumu"], 20),
        "onboarded": pd.date_range("2024-01-01", periods=20, freq="MS")
                       .strftime("%Y-%m-%d"),
    })
    txns = pd.DataFrame({
        "txn_id": [f"TX{i:05d}" for i in range(1, n + 1)],
        "agent_id": rng.choice(agents["agent_id"], n),
        "txn_type": rng.choice(["Deposit", "withdrawal", "DEPOSIT ",
                                "Withdrawal", "deposit"], n),
        "amount": rng.lognormal(7.5, 0.8, n).round(0).astype(str),
        "txn_date": (pd.to_datetime("2026-03-01")
                     + pd.to_timedelta(rng.integers(0, 60, n), unit="D"))
                    .strftime("%Y-%m-%d"),
    })
    idx = rng.choice(n, 30, replace=False)
    txns.loc[idx[:15], "amount"] = np.nan
    txns.loc[idx[15:20], "amount"] = "N/A"
    txns.loc[idx[20:25], "amount"] = "250000"
    txns.loc[idx[25:], "txn_date"] = txns.loc[idx[25:], "txn_date"].str.replace("-", "/")
    txns = pd.concat([txns, txns.sample(12, random_state=1)], ignore_index=True)
    txns.loc[rng.choice(len(txns), 8, replace=False), "agent_id"] = "AG099"
    agents.to_csv("agents.csv", index=False)
    txns.to_csv("agent_transactions.csv", index=False)


if __name__ == "__main__":
    generate_duka_sales()
    generate_agent_network()
