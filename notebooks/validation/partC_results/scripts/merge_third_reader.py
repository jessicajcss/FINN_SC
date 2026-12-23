"""Part C: final labels of the check sample with the blind third reader (protocol section-14 entry of 14 Dec 2026 14:15).

At the 105 points where A and B differ between 0 and 1, the third reader's answer becomes the final answer. The other
461 differing points keep the adjudication by B (labels/C_adjudication.csv). Points where A and B agree keep their
common answer. Control points are not changed.
Inputs (names are unique; found under DIR, DIR/labels, DIR/inputs, DIR/design, DIR/third_reader or DIR/tr):
  C_third_reader.csv (item, point, answer, conf, comment), third_reader_key.csv, C_adjudication.csv,
  C_labels_AI_<year>.csv, C_labels_<year>_B.csv
Outputs in OUT_DIR: C_adjudication_third_reader.csv, C_labels_<year>_adj_third_reader.csv, agreement_third_reader.txt
With --confirm (section-14 entry of 17 Dec 2026 08:50): C_third_reader_confirm.csv must hold exactly the four points
named there; its answers replace the earlier ones at those points only, and the outputs end in _confirmed
(C_adjudication_third_reader_confirmed.csv, C_labels_<year>_adj_third_reader_confirmed.csv,
agreement_third_reader_confirmed.txt). Without --confirm the outputs are those of 16 Dec.
Usage: python merge_third_reader.py DIR OUT_DIR VALMATH_DIR [--confirm]"""
import os, sys
import pandas as pd

DIR, OUT, VM = sys.argv[1], sys.argv[2], sys.argv[3]
CONFIRM = "--confirm" in sys.argv[4:]
TAG = "_confirmed" if CONFIRM else ""
sys.path.insert(0, VM)
import valmath as vm
SUBDIRS = ("", "labels", "inputs", "design", "third_reader", "tr", "inp/labels")


def find(name):
    hits = [os.path.join(DIR, s, name) for s in SUBDIRS if os.path.exists(os.path.join(DIR, s, name))]
    if len(hits) != 1:
        raise FileNotFoundError(f"{name}: found {len(hits)} copies under {DIR}")
    return hits[0]


YEARS = (2020, 2021, 2022)
SRC = "third reader P.T.O.S. (blind), received 16 Dec 2026"
T = pd.read_csv(find("C_third_reader.csv"), dtype={"conf": str, "comment": str}, keep_default_na=False)
if CONFIRM:
    CF = pd.read_csv(find("C_third_reader_confirm.csv"), dtype={"conf": str, "comment": str}, keep_default_na=False)
    FIXED = {(13, 13), (13, 25), (23, 22), (30, 14)}            # the four points named in the section-14 entry
    assert set(map(tuple, CF[["item", "point"]].values)) == FIXED and len(CF) == 4, "the confirmation must hold the four points"
    assert CF.answer.isin([0, 1, 9]).all() and CF.conf.isin(["h", "l", ""]).all() and (CF.comment.str.strip() != "").all()
    T = T.set_index(["item", "point"])
    CF = CF.set_index(["item", "point"])
    assert (CF.answer_before == T.loc[CF.index, "answer"]).all(), "answer_before must equal the answer of 16 Dec"
    T.loc[CF.index, ["answer", "conf", "comment"]] = CF[["answer", "conf", "comment"]].to_numpy()
    T.loc[CF.index, "comment"] = "confirmed 17 Dec: " + CF.comment
    T = T.reset_index()
    T["answer"] = T.answer.astype(int)
    SRC = "third reader P.T.O.S. (blind), received 16 Dec 2026, four points confirmed 17 Dec 2026"
K = pd.read_csv(find("third_reader_key.csv"))
assert len(T) == 145 and not T.duplicated(["item", "point"]).any(), "the file must hold all 145 points once"
assert set(map(tuple, T[["item", "point"]].values)) == set(map(tuple, K[["item", "point"]].values))
assert T.answer.isin([0, 1, 9]).all() and T.conf.isin(["h", "l", ""]).all()
M = K.merge(T, on=["item", "point"], validate="1:1")
ADJ = pd.read_csv(find("C_adjudication.csv"))
assert len(ADJ) == 566
TR = M[M.type == "disputed 0-1"].set_index(["year", "k", "point"])
assert len(TR) == 105
NEW = ADJ.copy()
NEW["final_B_adjudication"], NEW["reason_B_adjudication"] = ADJ.final, ADJ.reason
idx = NEW.set_index(["year", "k", "point"]).index
hit = idx.isin(TR.index)
assert hit.sum() == 105
q = TR.loc[idx[hit]]
NEW.loc[hit, "final"] = q.answer.to_numpy()
NEW.loc[hit, "reason"] = "third reader, confidence " + q.conf.replace("", "blank").to_numpy() + ": " + q.comment.to_numpy()
NEW.loc[hit, "source"] = SRC
os.makedirs(OUT, exist_ok=True)
NEW.to_csv(os.path.join(OUT, f"C_adjudication_third_reader{TAG}.csv"), index=False)
fin = NEW.set_index(["year", "k", "point"])
for y in YEARS:
    A = pd.read_csv(find(f"C_labels_AI_{y}.csv"))
    B = pd.read_csv(find(f"C_labels_{y}_B.csv"))
    J = B[["year", "k", "point", "answer"]].merge(A[["year", "k", "point", "answer"]], on=["year", "k", "point"],
                                                  suffixes=("_B", "_A"), validate="1:1")
    ans, ori = [], []
    for r in J.itertuples():
        t = (r.year, r.k, r.point)
        if r.answer_A == r.answer_B:
            ans.append(int(r.answer_A)); ori.append("A and B agree")
        else:
            ans.append(int(fin.loc[t, "final"])); ori.append("third reader" if fin.loc[t, "source"] == SRC else "adjudicated by B")
    J["answer"], J["origin"] = ans, ori
    J.sort_values(["k", "point"])[["year", "k", "point", "answer", "answer_A", "answer_B", "origin"]].to_csv(
        os.path.join(OUT, f"C_labels_{y}_adj_third_reader{TAG}.csv"), index=False)

# agreement (protocol section-14 entry of 14 Dec 14:15: with A and B at the 105 points, with the common answer at the controls)
L = ["Part C, blind third reader (P.T.O.S.): agreement" + (" (four points confirmed on 17 Dec)" if CONFIRM else ""), ""]
D = M[M.type == "disputed 0-1"]
L.append(f"145 points; answers {T.answer.value_counts().sort_index().to_dict()}; confidence {T.conf.replace('', 'blank').value_counts().to_dict()}")
L.append(f"105 disputed points (A and B differ between 0 and 1): third reader {D.answer.value_counts().sort_index().to_dict()}")
L.append(pd.crosstab([D.answer_a, D.answer_b], D.answer, rownames=["A", "B"], colnames=["third reader"]).to_string())
d01 = D[D.answer.isin([0, 1])]
for who in ("answer_a", "answer_b"):
    po, ka = vm.cohen_kappa(d01[who].to_numpy(), d01.answer.to_numpy())
    L.append(f"third reader vs {who[-1].upper()} on the {len(d01)} disputed points answered 0 or 1: "
             f"same answer at {int((d01[who] == d01.answer).sum())} ({100 * po:.1f}%), Cohen's kappa {ka:.3f}")
s = NEW[hit]
L.append(f"final answers changed against the adjudication by B: {int((s.final != s.final_B_adjudication).sum())} of 105")
L.append(pd.crosstab(s.final_B_adjudication, s.final, rownames=["adjudication by B"], colnames=["third reader"]).to_string())
C = M[M.type != "disputed 0-1"]
for t_, g in C.groupby("type"):
    L.append(f"{t_}: {len(g)} points; third reader {g.answer.value_counts().sort_index().to_dict()}; "
             f"equal to the common answer at {int((g.answer == g.answer_a).sum())}")
c01 = C[C.answer.isin([0, 1])]
po, ka = vm.cohen_kappa(c01.answer_a.to_numpy(), c01.answer.to_numpy())
L.append(f"40 controls: agreement with the common answer {100 * po:.1f}%, Cohen's kappa {ka:.3f}")
open(os.path.join(OUT, f"agreement_third_reader{TAG}.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
