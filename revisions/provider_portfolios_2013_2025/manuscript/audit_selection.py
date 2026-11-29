"""Replay the six-case stratified documentary screen using frozen public OCI rows."""
import hashlib
from pathlib import Path
import pandas as pd

# Rows excluded by the prior project-family review and Angola country screen.
examined = [457, 944, 1572, 1968, 2381, 2705, 2928, 2930, 2958, 2978, 3259, 3370, 3592, 3650, 3656, 3684, 3759, 3803, 3804, 3839, 4237, 4305, 4387, 4675, 4900, 6652, 6666, 6734, 7969, 9925, 13133, 13134, 14529, 19368]
# Rows with instrument coding available to the selector at the time of sampling.
coded = [13, 99, 173, 274, 275, 445, 451, 456, 457, 526, 563, 567, 705, 810, 811, 954, 955, 956, 1640, 1794, 1829, 1859, 1867, 1872, 1894, 1904, 1913, 2106, 2118, 2189, 2208, 2218, 2381, 2399, 2745, 2928, 2930, 2958, 2978, 2991, 3099, 3204, 3234, 3338, 3442, 3446, 3526, 3546, 3581, 3592, 3650, 3654, 3656, 3658, 3684, 3692, 3719, 3747, 3803, 3804, 3818, 3828, 3829, 3839, 3928, 4004, 4026, 4028, 4032, 4100, 4101, 4106, 4114, 4133, 4159, 4237, 4305, 4352, 4353, 4355, 4387, 4563, 4629, 4647, 4658, 4675, 4753, 4760, 4772, 4778, 4786, 4918, 5226, 5244, 5276, 5373, 5441, 5455, 5484, 5527, 5528, 5641, 5672, 5673, 5823, 6112, 6114, 6235, 6315, 6316, 6317, 6318, 6376, 6479, 6523, 6544, 6555, 6556, 6557, 6652, 6666, 6725, 6729, 6734, 7297, 7340, 7503, 7742, 7801, 7805, 7907, 8127, 8245, 8250, 8255, 8273, 8274, 8455, 8650, 8724, 8936, 8947, 8955, 8957, 8961, 8988, 9259, 9264, 9275, 9326, 9571, 15669, 15670, 15720, 16054, 16063, 16150, 16155, 16166, 16177, 16206, 16210, 16503, 16504, 16647, 16668, 16816, 16841, 16939, 16940, 16947, 16948, 16952, 16958, 17100, 17101, 17526, 17550, 17576, 17577, 17593, 17633, 17634, 17694, 17707, 17741, 17818, 17886, 17946, 17981, 17991, 18014, 18018, 18019, 18025, 18029, 18032, 18130, 18284, 18664, 18730, 18786, 18905, 18913, 18922, 19031, 19375]
ledger = pd.read_csv(Path(__file__).parent / "data/assignments.csv")
eligible = ledger[(ledger.archive_usd > 0) & ~ledger.row.isin(examined)].copy()
eligible["instrument"] = eligible.mechanism.where(eligible.row.isin(coded))
eligible["tie"] = eligible.row.map(lambda row: hashlib.sha256(f"OCI-audit-20261128|{row}".encode()).hexdigest())
providers, instruments = set(), set()
selected = []
for start, end in [(2013, 2015), (2020, 2022), (2023, 2025)]:
    window = eligible.loc[eligible.FY.between(start, end)]
    low = window.archive_usd <= window.archive_usd.median()
    for size in [low, ~low]:
        pool = window.loc[size].copy()
        pool["new_provider"] = ~pool.institutionGroup.isin(providers)
        pool["new_instrument"] = pool.instrument.notna() & ~pool.instrument.isin(instruments)
        pick = pool.sort_values(["new_provider", "new_instrument", "tie"], ascending=[False, False, True]).iloc[0]
        selected.append(int(pick.row))
        providers.add(pick.institutionGroup)
        if pd.notna(pick.instrument):
            instruments.add(pick.instrument)
assert selected == [16503, 17881, 6479, 8569, 66, 19398], selected
print(selected)
