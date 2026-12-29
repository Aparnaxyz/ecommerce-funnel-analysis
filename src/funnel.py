"""Build one row per user with a flag for each funnel step reached."""
from pathlib import Path

import pandas as pd

STEPS = ["home", "search", "payment", "confirmation"]
FILES = {
    "home": "home_page_table.csv",
    "search": "search_page_table.csv",
    "payment": "payment_page_table.csv",
    "confirmation": "payment_confirmation_table.csv",
}


def load_users(raw_dir="data/raw"):
    raw = Path(raw_dir)
    users = pd.read_csv(raw / "user_table.csv", parse_dates=["date"])
    for step, name in FILES.items():
        ids = pd.read_csv(raw / name)["user_id"]
        users[step] = users["user_id"].isin(ids)
    return users


def check_funnel(users):
    """Every user who reached a step must have reached the step before it."""
    problems = {}
    for prev, step in zip(STEPS, STEPS[1:]):
        problems[f"{step} without {prev}"] = int((users[step] & ~users[prev]).sum())
    return problems


def step_table(users):
    """Users at each step, share of all users, and conversion from the previous step."""
    counts = users[STEPS].sum()
    out = pd.DataFrame({"users": counts})
    out["% of visitors"] = out["users"] / out["users"].iloc[0] * 100
    out["step conversion %"] = out["users"] / out["users"].shift(1) * 100
    return out.round(2)
