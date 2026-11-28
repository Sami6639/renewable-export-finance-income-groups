"""Run python window_wind.py from this revision. Prints manuscript sensitivity estimates.
Wind includes the OCI sector labels Wind and Wind and Solar. The row identifiers
below are derived from the frozen All Data sheet used by prepare.py.
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
WIND_ROWS = {13, 19, 261, 262, 522, 563, 711, 712, 713, 714, 715, 716,
    834, 1136, 1150, 1211, 1501, 1502, 1703, 1705, 1859, 1872, 1968, 1969,
    1970, 2156, 2244, 2246, 2705, 2725, 2728, 2886, 2928, 2930, 2958, 2978,
    3258, 3262, 3468, 3469, 3526, 3574, 3592, 3656, 3676, 3678, 3679, 3680,
    3684, 3803, 3804, 3839, 4237, 4305, 4387, 4629, 4647, 4675, 4690, 4772,
    4778, 4899, 5233, 5276, 5396, 5397, 5400, 5401, 5527, 5528, 5641, 5672,
    5709, 5727, 5931, 6112, 6114, 6479, 6652, 6666, 6734, 7019, 7117, 7472,
    7503, 7605, 7613, 7623, 7633, 7642, 7643, 7644, 7646, 7656, 7698, 7708,
    7742, 7805, 7969, 8431, 8432, 8455, 8568, 8570, 8677, 8748, 8758, 8759,
    8919, 8920, 8923, 8924, 8988, 9037, 9038, 9220, 9259, 9371, 9372, 9402,
    9416, 9629, 9630, 9636, 9733, 9734, 9812, 9925, 9934, 10056, 10159, 10165,
    10385, 10475, 10479, 10555, 10561, 10568, 10609, 10663, 10719, 10732, 10842, 10844,
    11112, 11189, 11234, 11266, 11338, 11356, 11551, 11865, 11924, 11945, 11972, 12286,
    12287, 12327, 12374, 12510, 12575, 12576, 12578, 12590, 12957, 12979, 13133, 13134,
    13284, 13388, 13585, 13654, 14024, 14214, 14220, 14384, 14558, 14635, 14636, 14889,
    14926, 14973, 15130, 15516, 15720, 16010, 16177, 16206, 16269, 16374, 16454, 16455,
    16584, 16668, 16791, 16792, 16826, 16879, 16892, 16958, 17004, 17005, 17053, 17070,
    17414, 17549, 17576, 17593, 17600, 17601, 17694, 17877, 17881, 17886, 18014, 18507,
    18514, 18635, 18761, 18889, 19141, 19279, 19310, 19368, 19398}

def profile(frame, start, end):
    records = frame[frame.FY.between(start, end) & frame.income.ne("?")]
    amounts = records.groupby("institutionGroup").USD.sum()
    amounts = amounts[amounts > 0]
    high = records[records.income.eq("H")].groupby("institutionGroup").USD.sum()
    return amounts / amounts.sum(), high.reindex(amounts.index, fill_value=0) / amounts

def compare(frame, first, last):
    w, h = profile(frame, *first)
    v, j = profile(frame, *last)
    common = w.index.intersection(v.index)
    initial = 100 * (w * h).sum()
    final = 100 * (v * j).sum()
    mix = 50 * ((v[common]-w[common]) * (j[common]+h[common])).sum()
    within = 50 * ((v[common]+w[common]) * (j[common]-h[common])).sum()
    return [initial, final, final-initial, mix, within]

if __name__ == "__main__":
    ledger = pd.read_csv(BASE / "data" / "analytic.csv")
    wind = ledger.row.isin(WIND_ROWS)
    assert wind.sum() == len(WIND_ROWS) == 225
    cases = [
        ("Main",ledger,(2020,2022),(2023,2025)),
        ("Omit FY2023",ledger,(2020,2022),(2024,2025)),
        ("Shift both windows",ledger,(2019,2021),(2022,2024)),
        ("Exclude wind in both windows",ledger[~wind],(2020,2022),(2023,2025)),
        ("Long comparison without FY2023",ledger,(2013,2015),(2024,2025)),
    ]
    print(pd.DataFrame([compare(z, a, b) for _, z, a, b in cases],
          index=[name for name, *_ in cases],
          columns=["Initial %","Final %","Change pp","Mix pp","Within pp"]).round(4).to_string())
    late_high = ledger[ledger.income.eq("H") & ledger.FY.between(2023,2025)]
    in_2023 = late_high[late_high.FY.eq(2023)]
    print("FY2023 share of late high-income dollars:", in_2023.USD.sum()/late_high.USD.sum())
    print("Wind share of FY2023 high-income dollars:",
          in_2023[in_2023.row.isin(WIND_ROWS)].USD.sum()/in_2023.USD.sum())
