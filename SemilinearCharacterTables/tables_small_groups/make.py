#!/usr/bin/env python3
"""Generate the branching-tree PDFs of semilinear character tables for all groups of order <= 8."""
import os, subprocess, sys

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- helpers
FLAGS = {}


def chi(k):
    return rf"\chi_{{{k}}}"


def mfmt(m):
    if m > 1:
        FLAGS["nontrivial"] = True
        return rf"\nt{{{m}}}"
    return str(m)


def table(corner, cols, sizes, rows, orb=None):
    """rows: list of (label, values). orb: None, or list of (orbit size, m) covering the rows in order."""
    n = len(cols)
    brace = bool(orb) and any(s > 1 for s, _ in orb)
    spec = "c|" + "r" * n
    h1 = h2 = ""
    if orb:
        FLAGS["m"] = True
        spec += r"|c@{\ }c" if brace else "|c"
        h1 = (" & " if brace else "") + r" & m(\chi)"
        h2 = (" & " if brace else "") + " & "
    if brace:
        FLAGS["orbit"] = True
    lines = [corner + " & " + " & ".join(cols) + h1 + r" \\",
             r"\# & " + " & ".join(str(s) for s in sizes) + h2 + r" \\ \hline"]
    tails = [""] * len(rows)
    if orb:
        assert sum(s for s, _ in orb) == len(rows), (corner, orb, len(rows))
        i = 0
        for s, m in orb:
            if s == 1:
                tails[i] = (" & " if brace else "") + " & " + mfmt(m)
            else:
                assert s == 2
                tails[i] = r" & \orb & \multirow{2}{*}{$" + mfmt(m) + "$}"
                tails[i + 1] = " & & "
            i += s
    for (lab, vals), t in zip(rows, tails):
        assert len(vals) == n, (corner, lab, vals)
        lines.append(lab + " & " + " & ".join(str(v) for v in vals) + t + r" \\")
    lines[-1] = lines[-1][:-3]
    return r"$\begin{array}{" + spec + "}\n" + "\n".join(lines) + r"\end{array}$"


def z(n, e):
    e %= n
    if e == 0:
        return "1"
    if 2 * e == n:
        return "-1"
    if n == 4:
        return {1: "i", 3: "-i"}[e]
    if n == 8 and e % 2 == 0:
        return z(4, e // 2)
    return rf"\zeta_{n}" if e == 1 else rf"\zeta_{n}^{e}"


def xp(k, g="x"):
    return "1" if k == 0 else (g if k == 1 else f"{g}^{k}")


def cyc_rows(n):
    return [(chi(k + 1), [z(n, k * j) for j in range(n)]) for k in range(n)]


def ones(n):
    return (chi(1), ["1"] * n)


def H(text, sub, *kids):
    subs = [sub] if isinstance(sub, str) else (sub or [])
    t = text
    for j, s in enumerate(subs):
        t += (r"\\[1pt] " if j == 0 else r"\\ ") + r"{\footnotesize " + s + "}"
    return ("hnode", t, kids)


def C(text, *kids, sub=None):
    t = text + (r"\\[1pt] {\footnotesize " + sub + "}" if sub else "")
    return ("cond", t, kids)


# ---------------------------------------------------------------- common tables
def T1():
    return table("C_1", ["1"], [1], [(chi(1), ["1"])])


def Tc2(el, m2=None, m_col=True):
    return table("C_2", ["1", el], [1, 1], [(chi(1), [1, 1]), (chi(2), [1, -1])],
                 orb=[(1, 1), (1, m2)] if m_col else None)


def Tc3lin(els, orb=None):
    return table("C_3", els, [1, 1, 1],
                 [ones(3), (chi(2), [1, r"\zeta_3", r"\zeta_3^2"]), (chi(3), [1, r"\zeta_3^2", r"\zeta_3"])], orb)


def Tc3real(els, orb=None):
    return table("C_3", els, [1, 1, 1], [ones(3), (chi(2), [2, -1, -1])], orb)


def Tc4lin(els, orb=None):
    return table("C_4", els, [1] * 4,
                 [ones(4), (chi(2), [1, -1, 1, -1]), (chi(3), [1, "i", -1, "-i"]), (chi(4), [1, "-i", -1, "i"])], orb)


def Tc4real(els, orb=None):
    return table("C_4", els, [1] * 4, [ones(4), (chi(2), [1, -1, 1, -1]), (chi(3), [2, 0, -2, 0])], orb)


NL = r"N_{L/K}(L^{\times})"
GAL = r"\mathrm{Gal}(L/K)"

# ---------------------------------------------------------------- the groups
GROUPS = {}


def group(name, root, title, auto=False):
    def deco(f):
        GROUPS[name] = (root, title, auto, f)
        return f
    return deco


@group("C1", "C_1", "C_1")
def _():
    return [H("$H = C_1$", "$L = K$", T1())]


@group("C2", "C_2", r"C_2 = \langle x \rangle")
def _():
    return [H("$H = 1$", f"${GAL} \\cong C_2$", T1()),
            H("$H = C_2$", "$L = K$", Tc2("x", m_col=False))]


@group("C3", "C_3", r"C_3 = \langle x \rangle")
def _():
    els = ["1", "x", "x^2"]
    return [H("$H = 1$", f"${GAL} \\cong C_3$", T1()),
            H("$H = C_3$", "$L = K$",
              C(r"$\zeta_3 \in L$", Tc3lin(els)),
              C(r"$\zeta_3 \notin L$", Tc3real(els)))]


@group("C4", "C_4", r"C_4 = \langle x \rangle")
def _():
    els = [xp(k) for k in range(4)]
    return [H("$H = 1$", f"${GAL} \\cong C_4$", T1()),
            H(r"$H = \langle x^2 \rangle \cong C_2$", "$[L:K] = 2$",
              C(f"$-1 \\in {NL}$", Tc2("x^2", 1)),
              C(f"$-1 \\notin {NL}$", Tc2("x^2", 2))),
            H("$H = C_4$", "$L = K$",
              C(r"$i \in L$", Tc4lin(els)),
              C(r"$i \notin L$", Tc4real(els)))]


def v4rows():
    return [ones(4), (chi(2), [1, 1, -1, -1]), (chi(3), [1, -1, 1, -1]), (chi(4), [1, -1, -1, 1])]


@group("C2xC2", r"C_2 \times C_2", r"C_2 \times C_2 = \langle x \rangle \times \langle y \rangle", auto=True)
def _():
    return [H("$H = 1$", f"${GAL} \\cong C_2 \\times C_2$", T1()),
            H(r"$H = \langle x \rangle \cong C_2$", "$[L:K] = 2$", Tc2("x", 1)),
            H(r"$H = C_2 \times C_2$", "$L = K$",
              table(r"C_2^2", ["1", "x", "y", "xy"], [1] * 4, v4rows()))]


@group("C5", "C_5", r"C_5 = \langle x \rangle")
def _():
    els = [xp(k) for k in range(5)]
    e, f = r"\eta", r"\eta'"
    return [H("$H = 1$", f"${GAL} \\cong C_5$", T1()),
            H("$H = C_5$", "$L = K$",
              C(r"$L \cap \Q(\zeta_5) = \Q(\zeta_5)$", table("C_5", els, [1] * 5, cyc_rows(5))),
              C(r"$L \cap \Q(\zeta_5) = \Q(\sqrt{5})$",
                table("C_5", els, [1] * 5, [ones(5), (chi(2), [2, e, f, f, e]), (chi(3), [2, f, e, e, f])]),
                sub=r"$\eta = \zeta_5 + \zeta_5^4 = \tfrac{-1+\sqrt5}{2}$, \ $\eta' = \zeta_5^2 + \zeta_5^3 = \tfrac{-1-\sqrt5}{2}$"),
              C(r"$L \cap \Q(\zeta_5) = \Q$",
                table("C_5", els, [1] * 5, [ones(5), (chi(2), [4, -1, -1, -1, -1])])))]


@group("C6", "C_6", r"C_6 = \langle x \rangle")
def _():
    els = [xp(k) for k in range(6)]
    e3 = ["1", "x^2", "x^4"]
    z3, z32 = r"\zeta_3", r"\zeta_3^2"
    full = table("C_6", els, [1] * 6, [
        ones(6),
        (chi(2), [1, "-" + z3, z32, -1, z3, "-" + z32]),
        (chi(3), [1, z32, z3, 1, z32, z3]),
        (chi(4), [1, -1, 1, -1, 1, -1]),
        (chi(5), [1, z3, z32, 1, z3, z32]),
        (chi(6), [1, "-" + z32, z3, -1, z32, "-" + z3])])
    real = table("C_6", els, [1] * 6, [
        ones(6), (chi(2), [1, -1, 1, -1, 1, -1]),
        (chi(3), [2, -1, -1, 2, -1, -1]), (chi(4), [2, 1, -1, -2, -1, 1])])
    return [H("$H = 1$", f"${GAL} \\cong C_6$", T1()),
            H(r"$H = \langle x^3 \rangle \cong C_2$", "$[L:K] = 3$", Tc2("x^3", 1)),
            H(r"$H = \langle x^2 \rangle \cong C_3$", "$[L:K] = 2$",
              C(r"$\zeta_3 \in K$", Tc3lin(e3, [(1, 1)] * 3)),
              C(r"$\zeta_3 \in L$, $\zeta_3 \notin K$", Tc3lin(e3, [(1, 1), (2, 1)])),
              C(r"$\zeta_3 \notin L$", Tc3real(e3, [(1, 1), (1, 1)]))),
            H("$H = C_6$", "$L = K$",
              C(r"$\zeta_3 \in L$", full),
              C(r"$\zeta_3 \notin L$", real))]


@group("S3", "S_3", "S_3")
def _():
    e3 = ["1", "(123)", "(132)"]
    return [H("$H = 1$", f"${GAL} \\cong S_3$", T1()),
            H(r"$H = A_3 \cong C_3$", "$[L:K] = 2$",
              C(r"$\zeta_3 \in K$", Tc3lin(e3, [(1, 1), (2, 1)])),
              C(r"$\zeta_3 \in L$, $\zeta_3 \notin K$", Tc3lin(e3, [(1, 1)] * 3)),
              C(r"$\zeta_3 \notin L$", Tc3real(e3, [(1, 1), (1, 1)]))),
            H("$H = S_3$", "$L = K$",
              table("S_3", ["1", "(12)", "(123)"], [1, 3, 2],
                    [ones(3), (chi(2), [1, -1, 1]), (chi(3), [2, 0, -1])]))]


@group("C7", "C_7", r"C_7 = \langle x \rangle")
def _():
    els = [xp(k) for k in range(7)]
    t1, t2, t3 = r"\theta_1", r"\theta_2", r"\theta_3"
    e, f = r"\eta", r"\overline{\eta}"
    return [H("$H = 1$", f"${GAL} \\cong C_7$", T1()),
            H("$H = C_7$", "$L = K$",
              C(r"$L \cap \Q(\zeta_7) = \Q(\zeta_7)$", table("C_7", els, [1] * 7, cyc_rows(7))),
              C(r"$L \cap \Q(\zeta_7) = \Q(\zeta_7 + \zeta_7^{-1})$",
                table("C_7", els, [1] * 7, [ones(7),
                                            (chi(2), [2, t1, t2, t3, t3, t2, t1]),
                                            (chi(3), [2, t2, t3, t1, t1, t3, t2]),
                                            (chi(4), [2, t3, t1, t2, t2, t1, t3])]),
                sub=r"$\theta_k = \zeta_7^{k} + \zeta_7^{-k}$"),
              C(r"$L \cap \Q(\zeta_7) = \Q(\sqrt{-7})$",
                table("C_7", els, [1] * 7, [ones(7),
                                            (chi(2), [3, e, e, f, e, f, f]),
                                            (chi(3), [3, f, f, e, f, e, e])]),
                sub=r"$\eta = \zeta_7 + \zeta_7^2 + \zeta_7^4 = \tfrac{-1+\sqrt{-7}}{2}$"),
              C(r"$L \cap \Q(\zeta_7) = \Q$",
                table("C_7", els, [1] * 7, [ones(7), (chi(2), [6] + [-1] * 6)])))]


@group("C8", "C_8", r"C_8 = \langle x \rangle")
def _():
    els = [xp(k) for k in range(8)]
    e4 = ["1", "x^2", "x^4", "x^6"]
    alt = (chi(2), [1, -1] * 4)
    r2, ir2 = r"\sqrt{2}", r"i\sqrt{2}"
    NLi = r"N_{L(i)/K(i)}(L(i)^{\times})"

    def ind(k):
        return rf"$\mathrm{{ind}}\,(L/K, \sigma(x), -1) = {k}$"

    def both(a, b):
        return (f"$-1 {a} {NL}$" + r"\\ " + f"$i {b} {NLi}$")

    tQz = table("C_8", els, [1] * 8, cyc_rows(8))
    tQi = table("C_8", els, [1] * 8, [
        ones(8), alt,
        (chi(3), [1, "i", -1, "-i"] * 2), (chi(4), [1, "-i", -1, "i"] * 2),
        (chi(5), [2, 0, "2i", 0, -2, 0, "-2i", 0]), (chi(6), [2, 0, "-2i", 0, -2, 0, "2i", 0])])
    tQr2 = table("C_8", els, [1] * 8, [
        ones(8), alt, (chi(3), [2, 0, -2, 0] * 2),
        (chi(4), [2, r2, 0, "-" + r2, -2, "-" + r2, 0, r2]),
        (chi(5), [2, "-" + r2, 0, r2, -2, r2, 0, "-" + r2])])
    tQir2 = table("C_8", els, [1] * 8, [
        ones(8), alt, (chi(3), [2, 0, -2, 0] * 2),
        (chi(4), [2, ir2, 0, ir2, -2, "-" + ir2, 0, "-" + ir2]),
        (chi(5), [2, "-" + ir2, 0, "-" + ir2, -2, ir2, 0, ir2])])
    tQ = table("C_8", els, [1] * 8, [
        ones(8), alt, (chi(3), [2, 0, -2, 0] * 2), (chi(4), [4, 0, 0, 0, -4, 0, 0, 0])])

    return [H("$H = 1$", f"${GAL} \\cong C_8$", T1()),
            H(r"$H = \langle x^4 \rangle \cong C_2$", "$[L:K] = 4$",
              C(ind(1), Tc2("x^4", 1)),
              C(ind(2), Tc2("x^4", 2)),
              C(ind(4), Tc2("x^4", 4))),
            H(r"$H = \langle x^2 \rangle \cong C_4$", "$[L:K] = 2$",
              C(r"$i \in K$",
                C(f"$i \\in {NL}$", Tc4lin(e4, [(1, 1)] * 4)),
                C(f"$i \\notin {NL}$", Tc4lin(e4, [(1, 1), (1, 1), (1, 2), (1, 2)]))),
              C(r"$i \in L$, $i \notin K$",
                C(f"$-1 \\in {NL}$", Tc4lin(e4, [(1, 1), (1, 1), (2, 1)])),
                C(f"$-1 \\notin {NL}$", Tc4lin(e4, [(1, 1), (1, 2), (2, 1)]))),
              C(r"$i \notin L$",
                C(both(r"\in", r"\in"), Tc4real(e4, [(1, 1), (1, 1), (1, 1)])),
                C(both(r"\in", r"\notin"), Tc4real(e4, [(1, 1), (1, 1), (1, 2)])),
                C(both(r"\notin", r"\in"), Tc4real(e4, [(1, 1), (1, 2), (1, 1)])),
                C(both(r"\notin", r"\notin"), Tc4real(e4, [(1, 1), (1, 2), (1, 2)])))),
            H("$H = C_8$", "$L = K$",
              C(r"$L \cap \Q(\zeta_8) = \Q(\zeta_8)$", tQz),
              C(r"$L \cap \Q(\zeta_8) = \Q(i)$", tQi),
              C(r"$L \cap \Q(\zeta_8) = \Q(\sqrt{2})$", tQr2),
              C(r"$L \cap \Q(\zeta_8) = \Q(i\sqrt{2})$", tQir2),
              C(r"$L \cap \Q(\zeta_8) = \Q$", tQ))]


@group("C4xC2", r"C_4 \times C_2", r"C_4 \times C_2 = \langle x \rangle \times \langle y \rangle", auto=True)
def _():
    ex = [xp(k) for k in range(4)]
    eh = ["1", "x^2", "y", "x^2y"]
    els = ex + ["y", "xy", "x^2y", "x^3y"]
    NLy = r"N_{L_y/K}(L_y^{\times})"
    full = table(r"C_4 \times C_2", els, [1] * 8, [
        ones(8),
        (chi(2), [1, -1, 1, -1, 1, -1, 1, -1]),
        (chi(3), [1, "i", -1, "-i", 1, "i", -1, "-i"]),
        (chi(4), [1, "-i", -1, "i", 1, "-i", -1, "i"]),
        (chi(5), [1, 1, 1, 1, -1, -1, -1, -1]),
        (chi(6), [1, -1, 1, -1, -1, 1, -1, 1]),
        (chi(7), [1, "i", -1, "-i", -1, "-i", 1, "i"]),
        (chi(8), [1, "-i", -1, "i", -1, "i", 1, "-i"])])
    real = table(r"C_4 \times C_2", els, [1] * 8, [
        ones(8),
        (chi(2), [1, 1, 1, 1, -1, -1, -1, -1]),
        (chi(3), [1, -1, 1, -1, 1, -1, 1, -1]),
        (chi(4), [1, -1, 1, -1, -1, 1, -1, 1]),
        (chi(5), [2, 0, -2, 0, 2, 0, -2, 0]),
        (chi(6), [2, 0, -2, 0, -2, 0, 2, 0])])
    return [H("$H = 1$", f"${GAL} \\cong C_4 \\times C_2$", T1()),
            H(r"$H = \langle x^2 \rangle \cong C_2$", [f"${GAL} \\cong C_2 \\times C_2$", r"$L_y = L^{\sigma_y}$"],
              C(f"$-1 \\in {NLy}$", Tc2("x^2", 1)),
              C(f"$-1 \\notin {NLy}$", Tc2("x^2", 2))),
            H(r"$H = \langle y \rangle \cong C_2$", f"${GAL} \\cong C_4$", Tc2("y", 1)),
            H(r"$H = \langle x^2, y \rangle \cong C_2 \times C_2$", "$[L:K] = 2$",
              C(f"$-1 \\in {NL}$", table("C_2^2", eh, [1] * 4, v4rows(), [(1, 1)] * 4)),
              C(f"$-1 \\notin {NL}$", table("C_2^2", eh, [1] * 4, v4rows(), [(1, 1), (1, 1), (1, 2), (1, 2)]))),
            H(r"$H = \langle x \rangle \cong C_4$", "$[L:K] = 2$",
              C(r"$i \in K$", Tc4lin(ex, [(1, 1)] * 4)),
              C(r"$i \in L$, $i \notin K$", Tc4lin(ex, [(1, 1), (1, 1), (2, 1)])),
              C(r"$i \notin L$", Tc4real(ex, [(1, 1)] * 3))),
            H(r"$H = C_4 \times C_2$", "$L = K$",
              C(r"$i \in L$", full),
              C(r"$i \notin L$", real))]


@group("C2xC2xC2", "C_2^3",
       r"C_2 \times C_2 \times C_2 = \langle x \rangle \times \langle y \rangle \times \langle z \rangle", auto=True)
def _():
    full = table("C_2^3", ["1", "x", "y", "z", "xy", "yz", "xz", "xyz"], [1] * 8, [
        ones(8),
        (chi(2), [1, 1, 1, -1, 1, -1, -1, -1]),
        (chi(3), [1, 1, -1, 1, -1, -1, 1, -1]),
        (chi(4), [1, 1, -1, -1, -1, 1, -1, 1]),
        (chi(5), [1, -1, 1, 1, -1, 1, -1, -1]),
        (chi(6), [1, -1, 1, -1, -1, -1, 1, 1]),
        (chi(7), [1, -1, -1, 1, 1, -1, -1, 1]),
        (chi(8), [1, -1, -1, -1, 1, 1, 1, -1])])
    hxy = table("C_2^2", ["1", "x", "y", "xy"], [1] * 4,
                [ones(4), (chi(2), [1, -1, 1, -1]), (chi(3), [1, 1, -1, -1]), (chi(4), [1, -1, -1, 1])],
                [(1, 1)] * 4)
    return [H("$H = 1$", f"${GAL} \\cong C_2^3$", T1()),
            H(r"$H = \langle x \rangle \cong C_2$", f"${GAL} \\cong C_2 \\times C_2$", Tc2("x", 1)),
            H(r"$H = \langle x, y \rangle \cong C_2 \times C_2$", "$[L:K] = 2$", hxy),
            H("$H = C_2^3$", "$L = K$", full)]


def nonab8(name):
    return table(name, ["1", "a^2", "a", "b", "ab"], [1, 1, 2, 2, 2], [
        ones(5), (chi(2), [1, 1, 1, -1, -1]), (chi(3), [1, 1, -1, 1, -1]), (chi(4), [1, 1, -1, -1, 1])])


def nonab8full(name, d):
    return table(name, ["1", "a^2", "a", "b", "ab"], [1, 1, 2, 2, 2], [
        ones(5), (chi(2), [1, 1, 1, -1, -1]), (chi(3), [1, 1, -1, 1, -1]), (chi(4), [1, 1, -1, -1, 1]),
        (chi(5), [d, -d, 0, 0, 0])])


@group("D4", "D_4", r"D_4 = \langle a, b \mid a^4,\ b^2,\ bab = a^{-1} \rangle", auto=True)
def _():
    ea = [xp(k, "a") for k in range(4)]
    NLb = r"N_{L_b/K}(L_b^{\times})"
    return [H("$H = 1$", f"${GAL} \\cong D_4$", T1()),
            H(r"$H = \langle a^2 \rangle \cong C_2$",
              [f"${GAL} \\cong C_2 \\times C_2$", r"$L^{\sigma_a} = K(\sqrt{d})$, \ $L_b = L^{\sigma_b}$"],
              C(f"$-d \\in {NLb}$", Tc2("a^2", 1)),
              C(f"$-d \\notin {NLb}$", Tc2("a^2", 2))),
            H(r"$H = \langle a \rangle \cong C_4$", "$[L:K] = 2$",
              C(r"$i \in K$", Tc4lin(ea, [(1, 1), (1, 1), (2, 1)])),
              C(r"$i \in L$, $i \notin K$", Tc4lin(ea, [(1, 1)] * 4)),
              C(r"$i \notin L$", Tc4real(ea, [(1, 1)] * 3))),
            H(r"$H = \langle a^2, b \rangle \cong C_2 \times C_2$", "$[L:K] = 2$",
              table("C_2^2", ["1", "a^2", "b", "a^2b"], [1] * 4, v4rows(), [(1, 1), (1, 1), (2, 1)])),
            H("$H = D_4$", "$L = K$", nonab8full("D_4", 2))]


@group("Q8", "Q_8", r"Q_8 = \langle a, b \mid a^4,\ a^2 = b^2,\ bab^{-1} = a^{-1} \rangle", auto=True)
def _():
    ea = [xp(k, "a") for k in range(4)]
    return [H("$H = 1$", f"${GAL} \\cong Q_8$", T1()),
            H(r"$H = \langle a^2 \rangle \cong C_2$",
              [r"$L = K(\sqrt{\alpha}, \sqrt{\beta})$",
               r"$q = \langle \alpha, \beta, \alpha\beta \rangle \perp \langle -1, -1, -1 \rangle$"],
              C("$q$ hyperbolic", Tc2("a^2", 1)),
              C(r"$q$ isotropic,\\ not hyperbolic", Tc2("a^2", 2)),
              C("$q$ anisotropic", Tc2("a^2", 4))),
            H(r"$H = \langle a \rangle \cong C_4$", "$[L:K] = 2$",
              C(r"$i \in K$", Tc4lin(ea, [(1, 1), (1, 1), (2, 1)])),
              C(r"$i \in L$, $i \notin K$",
                C(f"$-1 \\in {NL}$", Tc4lin(ea, [(1, 1)] * 4)),
                C(f"$-1 \\notin {NL}$", Tc4lin(ea, [(1, 1), (1, 1), (1, 2), (1, 2)]))),
              C(r"$i \notin L$",
                C(r"$d = x^2 + y^2 + z^2$\\ {\footnotesize for some $x, y, z \in K$}", Tc4real(ea, [(1, 1)] * 3)),
                C(r"$d \neq x^2 + y^2 + z^2$\\ {\footnotesize for all $x, y, z \in K$}",
                  Tc4real(ea, [(1, 1), (1, 1), (1, 2)])),
                sub=r"$L = K(\sqrt{d})$")),
            H("$H = Q_8$", "$L = K$",
              C(r"$-1 = x^2 + y^2$\\ {\footnotesize for some $x, y \in L$}", nonab8full("Q_8", 2)),
              C(r"$-1 \neq x^2 + y^2$\\ {\footnotesize for all $x, y \in L$}", nonab8full("Q_8", 4)))]


# ---------------------------------------------------------------- LaTeX output
PRE = r"""\documentclass[border=10pt]{standalone}
\usepackage{amsmath,amssymb,multirow,array}
\usepackage[edges]{forest}
\usetikzlibrary{calc}
\definecolor{orng}{HTML}{FF7A1A}
\newcommand{\nt}[1]{\textcolor{orng}{\boldsymbol{#1}}}
\newcommand{\orb}{\multirow{2}{*}{$\textcolor{orng}{\left.\rule[-1.5ex]{0pt}{4.2ex}\right\}}$}}
\newcommand{\Q}{\mathbb{Q}}
\renewcommand{\arraystretch}{1.15}
"""


def macro_name(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return r"\Tab" + s


def build(name):
    root, title, auto, f = GROUPS[name]
    FLAGS.clear()
    kids = f()
    macros = []

    def render(node, depth):
        pad = "  " * depth
        if isinstance(node, str):
            mn = macro_name(len(macros))
            macros.append(rf"\newcommand{{{mn}}}{{{node}}}")
            return f"{pad}[{{{mn}}}]\n"
        style, text, ch = node
        return f"{pad}[{{{text}}}, {style}\n" + "".join(render(c, depth + 1) for c in ch) + f"{pad}]\n"

    body = "".join(render(k, 2) for k in kids)

    foot = (rf"${root}$ acts on a field $L$ of characteristic zero through "
            rf"$\sigma\colon {root} \to \mathrm{{Aut}}(L)$, with $H = \ker\sigma$ and $K = L^{{{root}}}$. "
            r"Each leaf is the character table of $H$ over $L$")
    if FLAGS.get("m"):
        foot += r", with its $\mathrm{Gal}(L/K)$-orbits"
        if FLAGS.get("orbit"):
            foot += r" (\textcolor{orng}{orange} brace)"
        foot += r" and semilinear Schur indices $m(\chi)$"
        if FLAGS.get("nontrivial"):
            foot += r"; non-trivial indices are in \textcolor{orng}{\bfseries orange}"
        foot += (rf". These are omitted when $H = 1$ or $H = {root}$, where they are trivial.")
    else:
        foot += "."
    if auto:
        foot += rf" Subgroups related by an automorphism of ${root}$ are listed once."

    tex = PRE + "\n".join(macros) + r"""
\begin{document}
\begin{forest}
  forked edges,
  for tree={
    grow'=east, anchor=west, child anchor=west, parent anchor=east,
    l sep=9mm, s sep=3.5mm, fork sep=4.5mm,
    edge={draw=black!70, line width=.7pt},
    font=\small, align=center,
  },
  where n children=0{tier=leaf, draw=black!55, line width=.4pt, inner xsep=5pt, inner ysep=7pt,
                     font=\footnotesize, fill=white}{},
  hnode/.style={draw=orng, line width=1.2pt, rounded corners=3pt, inner sep=5pt, fill=orng!8},
  cond/.style={draw=black!45, rounded corners=3pt, inner sep=4pt, fill=black!4},
  [{$""" + root + r"""$}, fill=black, text=white, rounded corners=3pt, inner sep=7pt, font=\Large
""" + body + r"""  ]
  \node[anchor=south west, font=\large\bfseries, inner sep=0pt]
    at ([yshift=7mm]current bounding box.north west)
    {The semilinear character tables of $""" + title + r"""$};
  \path let \p1=(current bounding box.south west), \p2=(current bounding box.south east) in
    node[anchor=north west, font=\footnotesize, align=flush left, inner sep=0pt, text=black!75,
         text width={max(\x2-\x1,11cm)}] at ([yshift=-6mm]\p1)
    {""" + foot + r"""};
\end{forest}
\end{document}
"""
    base = f"table_{name}"
    with open(os.path.join(OUT, base + ".tex"), "w") as fh:
        fh.write(tex)
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", base + ".tex"],
                       cwd=OUT, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"FAILED {name}\n" + r.stdout[-1500:])
        return False
    subprocess.run(["pdftoppm", "-r", "200", "-jpeg", "-jpegopt", "quality=95", "-singlefile",
                    base + ".pdf", base], cwd=OUT, check=True)
    return True


if __name__ == "__main__":
    names = sys.argv[1:] or list(GROUPS)
    ok = all([build(n) for n in names])
    for ext in ("aux", "log"):
        for n in names:
            p = os.path.join(OUT, f"table_{n}.{ext}")
            if os.path.exists(p):
                os.remove(p)
    print("ok" if ok else "errors", len(names))
