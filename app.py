import streamlit as st
import pulp
import numpy as np
import plotly.graph_objects as go
import pandas as pd

# --- STYLING & PAGE CONFIG ---
st.set_page_config(
    page_title="INSAT IMI - Optimization Workbench",
    page_icon="⚡",
    layout="wide"
)

# Custom INSAT Burgundy / Charcoal CSS
st.markdown("""
<style>
    .main-title {
        color: #6B1D2F;
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0;
    }
    .sub-title {
        color: #333333;
        font-size: 1.1rem;
        margin-top: 0;
    }
    [data-testid="stMetricValue"] {
        color: #6B1D2F;
    }
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<p class="main-title">INSAT — Recherche Opérationnelle Workbench</p>',
    unsafe_allow_html=True
)
st.markdown(
    '<p class="sub-title">Plateforme Web d\'Optimisation Linéaire & Analyse de Sensibilité (Filière IMI 4)</p>',
    unsafe_allow_html=True
)

# --- SIDEBAR: MODULAR CONTROL PANEL ---
st.sidebar.header("⚙️ Configuration du Problème")
mode = st.sidebar.radio(
    "Mode d'utilisation",
    ["📌 Cas d'Étude Présélectionnés (TP1 / TP2)", "🎛️ Constructeur Modulaire (Problème Personnalisé)"]
)

# Initialize variables
c1, c2 = 0.0, 0.0
objective_type = "Max"
constraints = []
is_integer = False
prob_title = ""

if mode == "📌 Cas d'Étude Présélectionnés (TP1 / TP2)":
    selected_tp = st.sidebar.selectbox(
        "Choisir un exercice :",
        [
            "TP1 - Exercice 1 (Maximisation z = 2x1 + 3x2)",
            "TP1 - Exercice 2 (KS Confection Textile)",
            "TP2 - Problème 1 (Production Artisanale)",
            "TP2 - Problème 2 (Minimisation Logistique)"
        ]
    )

    if "TP1 - Exercice 1" in selected_tp:
        prob_title = "TP1 - Exercice 1 : Maximisation Sous 3 Contraintes"
        c1, c2 = 2.0, 3.0
        objective_type = "Max"
        constraints = [
            {"label": "R1: Machine A", "a1": 1.0, "a2": 2.0, "type": "<=", "b": 12.0},
            {"label": "R2: Machine B", "a1": 2.0, "a2": 1.0, "type": "<=", "b": 10.0},
            {"label": "R3: Finition", "a1": 0.0, "a2": 1.0, "type": "<=", "b": 4.5}
        ]

    elif "TP1 - Exercice 2" in selected_tp:
        prob_title = "TP1 - Exercice 2 : Optimisation Textile (Plan Coton / Soie)"
        c1, c2 = 12.0, 14.0
        objective_type = "Max"
        constraints = [
            {"label": "M1: Filature", "a1": 2.0, "a2": 4.0, "type": "<=", "b": 120.0},
            {"label": "M2: Tissage", "a1": 1.0, "a2": 5.0, "type": "<=", "b": 150.0},
            {"label": "M3: Ennoblissement", "a1": 1.0, "a2": 0.333, "type": "<=", "b": 100.0}
        ]

    elif "TP2 - Problème 1" in selected_tp:
        prob_title = "TP2 - Problème 1 : Production Artisanale (Poterie & Émaux)"
        c1, c2 = 20.0, 60.0
        objective_type = "Max"
        constraints = [
            {"label": "C1: Charge de travail", "a1": -1.0, "a2": 4.0, "type": "<=", "b": 160.0},
            {"label": "C2: Écart de production", "a1": 1.0, "a2": -1.0, "type": "<=", "b": 30.0},
            {"label": "C3: Plafond global", "a1": 1.0, "a2": 1.0, "type": "<=", "b": 80.0}
        ]

    elif "TP2 - Problème 2" in selected_tp:
        prob_title = "TP2 - Problème 2 : Minimisation Logistique (Coussinets & Paliers)"
        c1, c2 = 7.0, 10.0
        objective_type = "Min"
        constraints = [
            {"label": "C1: Demande min Coussinets (x)", "a1": 1.0, "a2": 0.0, "type": ">=", "b": 4000.0},
            {"label": "C2: Demande min Paliers (y)", "a1": 0.0, "a2": 1.0, "type": ">=", "b": 5000.0},
            {"label": "C3: Matière première", "a1": 2.0, "a2": 3.0, "type": ">=", "b": 36000.0},
            {"label": "C4: Main d'œuvre max", "a1": 1.0, "a2": 0.5, "type": "<=", "b": 10000.0}
        ]

else:  # CONSTRUCTEUR PERSONNALISÉ
    prob_title = "Problème Personnalisé Sur Mesure"

    st.sidebar.subheader("1. Fonction Objectif")
    objective_type = st.sidebar.selectbox("Objectif", ["Max", "Min"])
    c1 = float(st.sidebar.number_input("Coefficient x1 (c1)", value=5.0, step=1.0))
    c2 = float(st.sidebar.number_input("Coefficient x2 (c2)", value=4.0, step=1.0))

    st.sidebar.subheader("2. Contraintes")
    num_constraints = st.sidebar.slider("Nombre de contraintes", 1, 5, 2)

    for i in range(num_constraints):
        st.sidebar.markdown(f"**Contrainte {i+1}**")
        col_a, col_b, col_c = st.sidebar.columns(3)
        a1_val = float(col_a.number_input(f"a1_{i+1}", value=1.0, key=f"a1_{i}"))
        a2_val = float(col_b.number_input(f"a2_{i+1}", value=1.0, key=f"a2_{i}"))
        ctype = col_c.selectbox("Type", ["<=", ">=", "="], key=f"type_{i}")
        b_val = float(st.sidebar.number_input(f"Limite b_{i+1}", value=10.0, key=f"b_{i}"))
        constraints.append({
            "label": f"Contrainte {i+1}",
            "a1": a1_val,
            "a2": a2_val,
            "type": ctype,
            "b": b_val
        })

# Option variables entières
is_integer = st.sidebar.checkbox("🔒 Forcer variables entières (MILP / IP)", value=False)


# --- SOLVER ENGINE (PuLP Robust Solver) ---
def solve_lp_problem(c1, c2, obj_type, constraints_list, is_int):
    c1_f = float(c1)
    c2_f = float(c2)
    is_int_bool = bool(is_int)

    sense = pulp.LpMaximize if obj_type == "Max" else pulp.LpMinimize
    prob = pulp.LpProblem("LP_Problem", sense)

    cat = pulp.LpInteger if is_int_bool else pulp.LpContinuous

    # Syntaxe positionnelle compatible (name, lowBound, upBound, cat)
    x1 = pulp.LpVariable("x1", 0.0, None, cat)
    x2 = pulp.LpVariable("x2", 0.0, None, cat)

    prob += c1_f * x1 + c2_f * x2, "Objective"

    # PuLP sanitizes constraint names (spaces, ':' ...), so we use simple
    # internal names and keep the readable label for display only.
    internal_names = {}
    for idx, c in enumerate(constraints_list):
        a1_f = float(c["a1"])
        a2_f = float(c["a2"])
        b_f = float(c["b"])
        lhs = a1_f * x1 + a2_f * x2
        ctype = c["type"]

        name = f"ctr_{idx}"
        internal_names[c["label"]] = name

        if ctype == "<=":
            prob += (lhs <= b_f, name)
        elif ctype == ">=":
            prob += (lhs >= b_f, name)
        else:
            prob += (lhs == b_f, name)

    prob.solve(pulp.PULP_CBC_CMD(msg=False))

    status_str = pulp.LpStatus[prob.status]

    sol_x1 = pulp.value(x1) if pulp.value(x1) is not None else 0.0
    sol_x2 = pulp.value(x2) if pulp.value(x2) is not None else 0.0
    sol_z = pulp.value(prob.objective) if pulp.value(prob.objective) is not None else 0.0

    sensitivity_data = []
    for c in constraints_list:
        lbl = c["label"]
        a1_f = float(c["a1"])
        a2_f = float(c["a2"])
        b_f = float(c["b"])
        ctype = c["type"]

        lhs_val = a1_f * sol_x1 + a2_f * sol_x2
        slack = b_f - lhs_val if ctype == "<=" else lhs_val - b_f

        # Shadow price from dual (only meaningful for continuous LP)
        shadow_price = 0.0
        name = internal_names[lbl]
        if not is_int_bool and name in prob.constraints:
            try:
                sp = prob.constraints[name].pi
                if sp is not None:
                    shadow_price = sp
            except AttributeError:
                shadow_price = 0.0

        sensitivity_data.append({
            "Contrainte": lbl,
            "Formule": f"{a1_f}x1 + {a2_f}x2 {ctype} {b_f}",
            "Consommation": round(lhs_val, 2),
            "Limite (b)": b_f,
            "Écart (Slack)": round(abs(slack), 2),
            "Statut": "Saturée (Goulot)" if abs(slack) < 1e-4 else "Non-saturée",
            "Prix d'Ombre (Dual)": round(shadow_price, 4)
        })

    return sol_x1, sol_x2, sol_z, sensitivity_data, status_str


# Execute Solution
x1_opt, x2_opt, z_opt, sens_df, solve_status = solve_lp_problem(
    c1, c2, objective_type, constraints, is_integer
)

# --- MAIN DASHBOARD DISPLAY ---
st.subheader(f"📊 {prob_title}")

if solve_status != "Optimal":
    st.warning(f"⚠️ Statut du solveur : {solve_status}")

col_res1, col_res2, col_res3 = st.columns(3)
col_res1.metric("Variable x1 (Optimum)", f"{x1_opt:.2f}")
col_res2.metric("Variable x2 (Optimum)", f"{x2_opt:.2f}")
col_res3.metric(f"Valeur Objectif Z ({objective_type})", f"{z_opt:.2f} DTN")

tab_geo, tab_sens, tab_code = st.tabs([
    "📈 Domaine Réalisable 2D",
    "🔍 Analyse de Sensibilité & Dualité",
    "🐍 Code Python PuLP"
])

with tab_geo:
    st.markdown("#### Représentation Graphique de la Région Admissible")

    fig = go.Figure()
    max_range = max(float(x1_opt) * 1.8, float(x2_opt) * 1.8, 50.0)
    x_vals = np.linspace(0, max_range, 300)

    for c in constraints:
        a1_f = float(c["a1"])
        a2_f = float(c["a2"])
        b_f = float(c["b"])

        if a2_f != 0:
            y_line = (b_f - a1_f * x_vals) / a2_f
            y_line = np.maximum(0, y_line)
            fig.add_trace(go.Scatter(
                x=x_vals,
                y=y_line,
                mode='lines',
                name=f"{c['label']} ({a1_f}x1 + {a2_f}x2 = {b_f})"
            ))
        elif a1_f != 0:
            fig.add_vline(
                x=b_f / a1_f,
                line_dash="dash",
                annotation_text=c["label"]
            )

    fig.add_trace(go.Scatter(
        x=[x1_opt],
        y=[x2_opt],
        mode='markers+text',
        marker=dict(color='#6B1D2F', size=14, symbol='star'),
        text=[f" Optimum ({x1_opt:.1f}, {x2_opt:.1f})"],
        textposition="top right",
        name="Solution Optimale"
    ))

    fig.update_layout(
        xaxis_title="Variable x1",
        yaxis_title="Variable x2",
        xaxis=dict(range=[0, max_range]),
        yaxis=dict(range=[0, max_range]),
        height=500,
        margin=dict(l=20, r=20, t=30, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    st.plotly_chart(fig, use_container_width=True)

with tab_sens:
    st.markdown("#### Tableau Récapitulatif des Contraintes et Prix d'Ombre")
    st.dataframe(pd.DataFrame(sens_df), use_container_width=True)
    st.info(
        "💡 **Interprétation du Prix d'Ombre :** Il représente le gain (ou surcoût) "
        "marginal apporté à la fonction objectif pour chaque unité supplémentaire "
        "accordée à la ressource $b_i$."
    )

with tab_code:
    st.markdown("#### Code Source Auto-Généré pour ce Problème")

    constraints_code = "\n".join([
        f'prob += {c["a1"]} * x1 + {c["a2"]} * x2 {c["type"]} {c["b"]}, "{c["label"]}"'
        for c in constraints
    ])

    generated_code = f"""import pulp

# Instanciation du problème
prob = pulp.LpProblem("Optimization", pulp.Lp{'Maximize' if objective_type == 'Max' else 'Minimize'})
x1 = pulp.LpVariable("x1", 0, None, pulp.Lp{'Integer' if is_integer else 'Continuous'})
x2 = pulp.LpVariable("x2", 0, None, pulp.Lp{'Integer' if is_integer else 'Continuous'})

# Fonction objectif
prob += {c1} * x1 + {c2} * x2

# Contraintes
{constraints_code}

# Résolution
prob.solve()
print("Status:", pulp.LpStatus[prob.status])
print("x1 =", pulp.value(x1))
print("x2 =", pulp.value(x2))
print("Z =", pulp.value(prob.objective))
"""
    st.code(generated_code, language="python")
