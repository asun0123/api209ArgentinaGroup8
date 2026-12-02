"""Build the group-facing draft report PDF: outcomes, methods, results.
Plain language; decision tree explained illustratively + the formulas."""

from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                Table, TableStyle, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = Path(__file__).parent
OUT = HERE / "output"
PDF = HERE / "Nash_branch_report.pdf"

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DJV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DJV-B", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DJV-I", FD + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFontFamily("DJV", normal="DJV", bold="DJV-B", italic="DJV-I")

INK, INK2, MUTED = colors.HexColor("#0b0b0b"), colors.HexColor("#52514e"), colors.HexColor("#898781")
HAIR, HEADBG = colors.HexColor("#c3c2b7"), colors.HexColor("#f0efec")
BLUE = colors.HexColor("#2a78d6")

def st(name, **kw):
    base = dict(fontName="DJV", fontSize=9.5, leading=13.5, textColor=INK,
                spaceAfter=5)
    base.update(kw)
    return ParagraphStyle(name, **base)

S_TITLE = st("t", fontName="DJV-B", fontSize=16, leading=20, spaceAfter=2)
S_SUB = st("s", fontSize=9.5, textColor=INK2, spaceAfter=10)
S_H1 = st("h1", fontName="DJV-B", fontSize=12.5, leading=16, spaceBefore=12,
          spaceAfter=4, textColor=INK)
S_H2 = st("h2", fontName="DJV-B", fontSize=10.5, leading=14, spaceBefore=8,
          spaceAfter=3)
S_BODY = st("b")
S_BULLET = st("bl", leftIndent=14, bulletIndent=4, spaceAfter=3)
S_FORM = st("f", fontSize=9.5, leading=15, leftIndent=18, textColor=INK)
S_NOTE = st("n", fontSize=8.3, leading=11, textColor=INK2)
S_BOX = st("bx", fontSize=9.8, leading=14)

def tbl(data, widths, align_right_from=1, fs=8.6):
    t = Table(data, colWidths=widths, hAlign="LEFT")
    style = [
        ("FONTNAME", (0, 0), (-1, 0), "DJV-B"),
        ("FONTNAME", (0, 1), (-1, -1), "DJV"),
        ("FONTSIZE", (0, 0), (-1, -1), fs),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("BACKGROUND", (0, 0), (-1, 0), HEADBG),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, HAIR),
        ("LINEABOVE", (0, 0), (-1, 0), 0.7, HAIR),
        ("LINEBELOW", (0, -1), (-1, -1), 0.7, HAIR),
        ("ALIGN", (align_right_from, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    t.setStyle(TableStyle(style))
    return t

def fig(path, width):
    from PIL import Image as PILImage
    w, h = PILImage.open(path).size
    return Image(str(path), width=width, height=width * h / w)

P, B = Paragraph, lambda txt: Paragraph(f"• {txt}", S_BULLET)
story = []

story += [
    P("Teacher strikes and lost class time in Argentina", S_TITLE),
    P("What we found, how, and how much to trust it — regression + bargaining-game branch · "
      "draft for the group · Nov 19, 2026", S_SUB),
]

story.append(tbl([[P("<b>TL;DR.</b> Lost class time is the school-side factor that moves test scores most. "
    "Strikes — the biggest planned loss of class time — follow a simple logic: teachers strike where real "
    "wages eroded, where striking is nearly free, and where they cannot verify whether the province is "
    "really broke or just pleading poverty. A bargaining game built on that logic predicts which provinces "
    "strike a lot vs a little with correlation 0.72 against ten years of real strike data. Policy pointer: "
    "protect the real wage floor, add attendance incentives where provincial finances are stable, and make "
    "provincial books transparent so pleading poverty can't be a bluff.", S_BOX)]],
    [7.0 * inch], align_right_from=99))
story.append(Spacer(1, 6))

# ---------------------------------------------------------------- outcomes
story.append(P("1. Outcome variables", S_H1))
story += [
    B("<b>Student math score</b> — Aprender 2024 secondary census, final-year students "
      "(mean 471, SD 73). 323,518 students in 10,506 schools."),
    B("<b>Teacher absenteeism</b> — principal rates it as a problem, 1 “not a problem” "
      "to 4 “grave” (question dp32f). We also use <b>class suspensions</b> (dp32h) as a rough "
      "strike proxy — rough, because it also captures weather and infrastructure closures."),
    B("<b>Strike days per province per year</b> — actual counts, 1983–2014, from the "
      "Jaume &amp; Willén (2019) research dataset. We use the 2005–14 average per province as the "
      "main target the bargaining game must hit."),
]

# ---------------------------------------------------------------- models
story.append(P("2. Models we ran", S_H1))

story.append(P("Model A — student-level regression (does lost class time matter?)", S_H2))
story.append(P(
    "Regression of each student's math score on six groups of variables: family background (SES), "
    "student characteristics, school structure (sector, urban, province), <b>teacher time</b> "
    "(absenteeism, lateness, suspensions, daily instruction hours), resources, and school climate. "
    "Weighted with the official Aprender weights; standard errors clustered by school. We test each "
    "group jointly (F-tests) and check predictive value with 10-fold cross-validation, holding out "
    "whole schools.", S_BODY))

story.append(P("Model B — province-level regression (do strikes track wages?)", S_H2))
story.append(P(
    "Across the 24 provinces, the share of schools reporting absenteeism/suspension problems is "
    "regressed on two wage measures built from official salary data (CGECSE, inflation-adjusted): "
    "<b>gap</b> = how much the real teacher wage fell from 2023 to 2024, and <b>prem</b> = how the "
    "province's wage level compares with the national average. Fractional logit, schools as weights:",
    S_BODY))
story.append(P("P(problem) = Λ(a + b·gap + g·prem),  Λ = logistic function",
               S_FORM))

story.append(P("Model C — the bargaining game (the decision tree)", S_H2))
story.append(P(
    "This is the main model of this branch. One wage negotiation, played as a tree with four steps:",
    S_BODY))
story += [
    B("<b>Luck moves first.</b> The province has a good fiscal year (probability p) or a bad one "
      "(1−p). We measured p and the affordable raise in each state (g<sub>H</sub> good year, "
      "g<sub>L</sub> bad year, usually a cut) from each province's real revenue data, 2005–2025."),
    B("<b>The province makes an offer.</b> A broke province offers the cut g<sub>L</sub> — it's all "
      "it has. A province with money either offers the fair raise g<sub>H</sub>, or <b>bluffs</b>: "
      "pleads poverty and offers g<sub>L</sub> anyway."),
    B("<b>The union responds.</b> It sees a low offer but cannot tell a bluff from true poverty. "
      "It accepts, or strikes τ days. A strike day costs the teacher χ (docked pay plus any "
      "lost attendance bonus, minus whatever the day is worth outside). The strike forces the truth "
      "out: it ends in a settlement at what the province can really pay."),
    B("<b>Work backwards.</b> The union strikes only if bluffs are likely enough and striking is "
      "cheap enough; the province bluffs only if it's unlikely to get caught. Where those two "
      "calculations meet is the prediction."),
]
story.append(P(
    "Every province ends up in one of four situations: <b>deterred</b> (striking too costly — nobody "
    "strikes, wages quietly erode; Mendoza), <b>quiet</b> (union knows there's rarely hidden money), "
    "<b>screening</b> (bluffing and strikes both happen with some probability — strikes work as the "
    "union's lie detector), and <b>protest</b> (the offer is so bad that striking beats working even "
    "when everyone knows the province is broke — most provinces under the current adjustment).",
    S_BODY))
story.append(fig(OUT / "fig4_game_tree.png", 7.0 * inch))
story.append(Spacer(1, 4))

story.append(P("The formulas behind the picture", S_H2))
story.append(P(
    "All in units of one day's pay; T = 185 school days. The union's gain from striking instead of "
    "accepting the low offer, when the province truly has capacity v:", S_BODY))
story += [
    P("gain vs a bluffing province:   D<sub>H</sub> = T(g<sub>H</sub> − g<sub>L</sub>) "
      "− τ(χ + g<sub>H</sub>)", S_FORM),
    P("gain vs a truly broke one:    D<sub>L</sub> = −τ(χ + g<sub>L</sub>)", S_FORM),
    P("In the screening case, equilibrium requires the union to be exactly indifferent, which pins "
      "down how often the province bluffs (β) and how often the union strikes after a low offer (q):",
      S_BODY),
    P("belief that makes the union indifferent:   μ* = −D<sub>L</sub> / (D<sub>H</sub> "
      "− D<sub>L</sub>)", S_FORM),
    P("bluff rate:   β* = μ*(1−p) / (p(1−μ*))      "
      "strike response:   q* = TΔ / (TΔ + τ(m + s<sub>g</sub>)),  "
      "Δ = g<sub>H</sub> − g<sub>L</sub>", S_FORM),
    P("strike days per year:   E[days] = (pβ* + 1−p) · q* · τ · R",
      S_FORM),
    P("Regime boundaries: deterred if D<sub>H</sub> ≤ 0; protest if D<sub>L</sub> ≥ 0 "
      "(striking pays even against known poverty); screening in between. m and s<sub>g</sub> are the "
      "government's margin and per-day conflict cost; R = negotiation rounds per year. We fitted only "
      "τ (15 days per conflict) to match the national average; R = 2; strike costs χ come "
      "from each province's docking / attendance-bonus rules (still our coding, to be replaced by the "
      "group's Task 1 statute coding).", S_NOTE),
]

# ---------------------------------------------------------------- results
story.append(P("3. Results", S_H1))

story.append(P("A. Lost class time is the school-side variable that matters for scores", S_H2))
story.append(tbl([
    ["Variable group (joint test)", "F", "p", "CV R² when added"],
    ["Family background (SES)", "531.0", "<0.001", "0.110"],
    ["+ student characteristics", "537.4", "<0.001", "0.142"],
    ["+ school structure", "51.9", "<0.001", "0.175"],
    ["+ teacher time (absence, lateness, suspensions, hours)", "159.2", "<0.001", "0.189"],
    ["+ resources and climate", "10.5 / 5.0", "<0.001", "0.189"],
], [3.5 * inch, 0.9 * inch, 0.8 * inch, 1.5 * inch]))
story.append(Spacer(1, 3))
story += [
    B("Dropping the teacher-time group from the full model costs more out-of-sample predictive power "
      "than any other school-side group (CV R² 0.189 → 0.176)."),
    B("Daily instruction hours: <b>+9.7 points per category</b> (shortest vs longest day ≈ 39 "
      "points ≈ 0.5 SD). Teacher absenteeism: −2.2 per severity step, with a clean "
      "dose-response (minor −1.3, moderate −3.8, grave −7.0). For scale: private sector "
      "+17.9, repeating a grade −7.5."),
]

story.append(P("B. Where wages eroded, teachers are NOT absent more — and that's the clue", S_H2))
story.append(tbl([
    ["Outcome (share of schools)", "wage erosion (gap)", "wage premium (prem)", "joint χ²", "p"],
    ["Teacher absenteeism moderate/grave", "−0.26 (0.05)", "−0.33 (0.04)", "59", "<0.001"],
    ["Class suspensions a problem", "−2.46 (0.08)", "−0.42 (0.07)", "1088", "<0.001"],
], [2.5 * inch, 1.5 * inch, 1.5 * inch, 0.75 * inch, 0.55 * inch]))
story.append(P("Fractional logit coefficients (SE); n = 24 provinces; p-values overstate precision "
               "since regressors vary only at province level — read as patterns, not precise tests.",
               S_NOTE))
story.append(P(
    "The naive prediction — more erosion, more strikes — comes out <b>backwards</b>: suspensions are "
    "LOWER where 2024 wage cuts were deepest, and militant provinces hold wage premiums (erosion and "
    "premium correlate −0.60 across provinces). Reading: strikes are not a symptom of low wages; "
    "they are the weapon that prevents low wages. Patagonia struck and kept its premium; San Luis or "
    "Jujuy absorbed 20–40% real cuts with little conflict. You cannot see what strikes do by "
    "comparing provinces in one year — which is exactly why we built the game.", S_BODY))

story.append(P("C. The game predicts who strikes", S_H2))
story += [
    B("Predicted vs actual strike days across 24 provinces, 2005–14: <b>correlation r = 0.72</b> "
      "(rank correlation 0.69). Predicted national average 8.8 days/yr vs 8.6 actual."),
    B("Honesty check: freeze our hand-coded strike-cost inputs at the national median and rerun — "
      "the real fiscal data alone still gives r = 0.61. The fit is not baked in by our assumptions."),
    B("Where it fails: 2024 suspensions (r = 0.15). The model's own explanation: the current national "
      "adjustment pushes almost every province into <i>protest</i> mode, so provinces all look alike; "
      "and dp32h is a noisy strike measure."),
]
story.append(fig(OUT / "fig5_validation.png", 5.9 * inch))
story.append(Spacer(1, 4))

story.append(P("D. The same statute clause works differently in different provinces", S_H2))
story.append(P(
    "Counterfactuals from the game: full pay-docking or a Mendoza-style 10% attendance bonus "
    "eliminates predicted strikes in fiscally stable provinces (Buenos Aires, Córdoba — and matches "
    "what actually happened in Mendoza). But in Neuquén, whose oil-royalty revenues swing wildly, the "
    "same penalty mostly pushes the government to bluff more rather than ending conflict. There, the "
    "complement is <b>fiscal transparency</b>: if the union can verify the books, pleading poverty "
    "stops working and bluff-driven strikes disappear by construction. Transparency does nothing "
    "about protest strikes against genuine cuts — only the wage floor fixes those.", S_BODY))
story.append(fig(OUT / "fig6_counterfactuals.png", 5.9 * inch))
story.append(Spacer(1, 4))

story.append(P("How much to trust each claim", S_H2))
story.append(tbl([
    ["Claim", "Confidence", "Why"],
    [P("Lost class time is the binding school-side constraint on learning", S_NOTE), "High",
     P("Large n, survives school-grouped cross-validation, matches Memo 2 and the literature", S_NOTE)],
    [P("Wage erosion drives conflict; strikes defend wages", S_NOTE), "High",
     P("Found independently by Models B and C; game validated at r = 0.72 (0.61 with no hand-coded inputs)", S_NOTE)],
    [P("Attendance incentives stop strikes where finances are stable", S_NOTE), "Medium",
     P("One real case (Mendoza); docking rules partly adopted <i>because</i> of conflict; our codings, not yet the Task 1 statute coding", S_NOTE)],
    [P("Fiscal transparency would prevent bluff-driven strikes", S_NOTE), "Hypothesis",
     P("Follows from the model; indirect evidence only (strikes cluster in volatile-revenue provinces); no province ever varied transparency in our data", S_NOTE)],
], [2.6 * inch, 0.95 * inch, 3.3 * inch], align_right_from=99, fs=8.6))

story.append(P("Limitations (say these in the memo)", S_H2))
story += [
    B("Everything here is associational / calibrated — no random assignment anywhere; the assignment "
      "explicitly says causal estimates are out of scope."),
    B("24 provinces; principal reports are perceptions, not audited absence; dp32h mixes strikes with "
      "other closures."),
    B("Strike-cost codings (docking, presentismo) await the group's Task 1 statute coding — drop-in "
      "replacement, one CSV column."),
    B("Game validation is same-era, not out-of-sample; two game parameters (m, s<sub>g</sub>) fixed "
      "without a sensitivity sweep yet."),
]

doc = SimpleDocTemplate(str(PDF), pagesize=letter,
                        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                        topMargin=0.7 * inch, bottomMargin=0.7 * inch,
                        title="Teacher strikes and lost class time in Argentina — draft results")
doc.build(story)
print("wrote", PDF)
