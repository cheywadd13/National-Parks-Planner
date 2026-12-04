"""State normalization must preserve memberships and monthly grain."""
import unittest
import pandas as pd
from src.schema_plan import decompose_states


class NormalizationTests(unittest.TestCase):
    def test_multistate_round_trip_without_repeating_attributes(self):
        parks=pd.DataFrame([{"park_code":"TEST","park_name":"Test","state":"WY,ID,MT","latitude":44,"longitude":-110}])
        entities,links,states=decompose_states(parks)
        self.assertNotIn("state",entities)
        self.assertEqual(len(entities),1)
        self.assertEqual(links.state_code.tolist(),["ID","MT","WY"])
        self.assertEqual(len(states),3)
        self.assertFalse(links.duplicated(["park_code","state_code"]).any())

    def test_invalid_membership_fails_before_migration(self):
        with self.assertRaises(ValueError):
            decompose_states(pd.DataFrame([{"park_code":"TEST","state":"CA,,NV"}]))
