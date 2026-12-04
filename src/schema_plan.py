"""Lossless state-membership decomposition preview; never changes a database."""
import pandas as pd

from .etl.load import canonical_states


def decompose_states(parks):
    """Return normalized entities, membership and state domains; verify round trip."""
    original = parks.copy()
    original["state"] = original["state"].map(canonical_states)
    membership = original[["park_code","state"]].assign(
        state_code=original.state.str.split(",")).explode("state_code")[["park_code","state_code"]]
    membership = membership.drop_duplicates().sort_values(["park_code","state_code"]).reset_index(drop=True)
    states = membership[["state_code"]].drop_duplicates().sort_values("state_code").reset_index(drop=True)
    entity = original.drop(columns="state")
    rebuilt = membership.groupby("park_code").state_code.agg(",".join)
    if not original.set_index("park_code").state.sort_index().equals(rebuilt.sort_index().rename("state")):
        # pandas extension string vs object dtype is immaterial to SQL values.
        if original.set_index("park_code").state.sort_index().tolist() != rebuilt.sort_index().tolist():
            raise ValueError("State decomposition lost information")
    return entity, membership, states
