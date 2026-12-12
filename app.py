import pandas as pd
import plotly.graph_objects as go
import pulp
import streamlit as st

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="INSAT IMI - Optimization Workbench",
    page_icon="⚡",
    layout="wide",
)

# Style INSAT Bordeaux / Anthracite
st.markdown(
    """

""",
    unsafe_allow_html=True,
)

st.markdown(
    '<p>INSAT — Recherche Opérationnelle Workbench</p>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p>Plateforme Web d\'Optimisation Linéaire (TP1, TP2 & TP3'
    ' LINGO) — Filière IMI 4</p>',
    unsafe_allow_html=True,
)

# --- PANNEAU DE CONTRÔLE ---
st.sidebar.header("⚙️ Configuration du Problème")
mode = st.sidebar.radio(
    "Mode d'utilisation",
    [
        "📌 Cas d'Étude Présélectionnés (TP1 / TP2 / TP3)",
        "🎛️ Constructeur Personnalisé (2D)",
    ],
)

# Structure des données
objective_type = "Max"
var_names = ["x1", "x2"]
obj_coeffs = [0.0, 0.0]
constraints = []
is_integer_default = False
prob_title = ""

if mode == "📌 Cas d'Étude Présélectionnés (TP1 / TP2 / TP3)":
    selected_tp = st.sidebar.selectbox(
        "Choisir un exercice :",
        [
            "TP1 - Exercice 1 (Maximisation z = 2x1 + 3x2)",
            "TP1 - Exercice 2 (KS Confection Textile)",
            "TP2 - Problème 1 (Production Artisanale)",
            "TP2 - Problème 2 (Minimisation Logistique)",
            "TP3 - Exercice 1 (CARCO : Véhicules & Location Machine)",
            (
                "TP3 - Exercice 2 (Problème de Transport : 3 Origines x 4"
                " Destinations)"
            ),
        ],
    )

    if "TP1 - Exercice 1" in selected_tp:
        prob_title = "TP1 - Exercice 1 : Maximisation z = 2x1 + 3x2"
        var_names = ["x1", "x2"]
        obj_coeffs = [2.0, 3.0]
        objective_type = "Max"
        constraints = [
            {
                "label": "R1: Contrainte 1",
                "coeffs": [1.0, 6.0],
                "type": "<=",
                "b": 30.0,
            },
            {
                "label": "R2: Contrainte 2",
                "coeffs": [2.0, 2.0],
                "type": "<=",
                "b": 15.0,
            },
            {
                "label": "R3: Contrainte 3",
                "coeffs": [4.0, 1.0],
                "type": "<=",
                "b": 24.0,
            },
        ]
        is_integer_default = False

    elif "TP1 - Exercice 2" in selected_tp:
        prob_title = "TP1 - Exercice 2 : Optimisation Textile (KS Confection)"
        var_names = ["xLaine", "xCoton", "xSoie"]
        obj_coeffs = [7.0, 10.0, 12.0]
        objective_type = "Max"
        constraints = [
            {
                "label": "M1: Filature (<=120h)",
                "coeffs": [3.0, 2.0, 4.0],
                "type": "<=",
                "b": 120.0,
            },
            {
                "label": "M2: Tissage (<=150h)",
                "coeffs": [8.0, 7.0, 4.0],
                "type": "<=",
                "b": 150.0,
            },
            {
                "label": "M3: Ennoblissement (<=100h)",
                "coeffs": [0.7, 0.6, 0.3],
                "type": "<=",
                "b": 100.0,
            },
        ]
        is_integer_default = False

    elif "TP2 - Problème 1" in selected_tp:
        prob_title = "TP2 - Problème 1 : Production Artisanale (Poterie & Émaux)"
        var_names = ["xPoterie", "xEmaux"]
        obj_coeffs = [20.0, 60.0]
        objective_type = "Max"
        constraints = [
            {
                "label": "C1: Charge de travail",
                "coeffs": [-1.0, 4.0],
                "type": "<=",
                "b": 160.0,
            },
            {
                "label": "C2: Écart de production",
                "coeffs": [1.0, -1.0],
                "type": "<=",
                "b": 30.0,
            },
            {
                "label": "C3: Plafond global",
                "coeffs": [1.0, 1.0],
                "type": "<=",
                "b": 80.0,
            },
        ]
        is_integer_default = False

    elif "TP2 - Problème 2" in selected_tp:
        prob_title = (
            "TP2 - Problème 2 : Minimisation Logistique (Coussinets & Paliers)"
        )
        var_names = ["xCoussinets", "xPaliers"]
        obj_coeffs = [7.0, 10.0]
        objective_type = "Min"
        constraints = [
            {
                "label": "C1: Demande min Coussinets (A)",
                "coeffs": [1.0, 0.0],
                "type": ">=",
                "b": 4000.0,
            },
            {
                "label": "C2: Demande min Paliers (B)",
                "coeffs": [0.0, 1.0],
                "type": ">=",
                "b": 5000.0,
            },
            {
                "label": "C3: Matière première",
                "coeffs": [2.0, 3.0],
                "type": ">=",
                "b": 36000.0,
            },
            {
                "label": "C4: Main d'œuvre max",
                "coeffs": [1.0, 0.5],
                "type": "<=",
                "b": 10000.0,
            },
        ]
        is_integer_default = False

    elif "TP3 - Exercice 1" in selected_tp:
        prob_title = (
            "TP3 - Exercice 1 : Modèle CARCO (Véhicules & Location Machine)"
        )
        var_names = ["Voiture", "Camion", "Machine1"]
        obj_coeffs = [300.0, 400.0, -50.0]
        objective_type = "Max"
        constraints = [
            {
                "label": "Machine de type 2 (<=73)",
                "coeffs": [0.6, 0.7, 0.0],
                "type": "<=",
                "b": 73.0,
            },
            {
                "label": "Acier disponible (<=260t)",
                "coeffs": [2.0, 3.0, 0.0],
                "type": "<=",
                "b": 260.0,
            },
            {
                "label": "Machine de type 1 (0.8v + c <= m1)",
                "coeffs": [0.8, 1.0, -1.0],
                "type": "<=",
                "b": 0.0,
            },
            {
                "label": "Demande min Voitures (>=88)",
                "coeffs": [1.0, 0.0, 0.0],
                "type": ">=",
                "b": 88.0,
            },
            {
                "label": "Demande min Camions (>=26)",
                "coeffs": [0.0, 1.0, 0.0],
                "type": ">=",
                "b": 26.0,
            },
            {
                "label": "Plafond location Machine 1 (<=98)",
                "coeffs": [0.0, 0.0, 1.0],
                "type": "<=",
                "b": 98.0,
            },
        ]
        is_integer_default = True

    elif "TP3 - Exercice 2" in selected_tp:
        prob_title = (
            "TP3 - Exercice 2 : Problème de Transport (LINGO 3 Origines x 4"
            " Destinations)"
        )
        var_names = [f"x{i}{j}" for i in range(1, 4) for j in range(1, 5)]
        costs = [
            [264.0, 130.0, 139.0, 160.0],
            [279.0, 244.0, 146.0, 307.0],
            [200.0, 166.0, 66.0, 278.0],
        ]
        obj_coeffs = [costs[i][j] for i in range(3) for j in range(4)]
        objective_type = "Min"
        constraints = []

        offres = [9.0, 17.0, 9.0]
        for i in range(3):
            coeffs = [0.0] * 12
            for j in range(4):
                coeffs[i * 4 + j] = 1.0
            constraints.append({
                "label": f"Offre Origine O{i+1} (= {offres[i]})",
                "coeffs": coeffs,
                "type": "=",
                "b": offres[i],
            })

        demandes = [10.0, 14.0, 7.0, 4.0]
        for j in range(4):
            coeffs = [0.0] * 12
            for i in range(3):
                coeffs[i * 4 + j] = 1.0
            constraints.append({
                "label": f"Demande Destination D{j+1} (= {demandes[j]})",
                "coeffs": coeffs,
                "type": "=",
                "b": demandes[j],
            })
        is_integer_default = False

else:  # CONSTRUCTEUR PERSONNALISÉ
    prob_title = "Problème Personnalisé Sur Mesure (2D)"
    var_names = ["x1", "x2"]
    objective_type = st.sidebar.selectbox("Objectif", ["Max", "Min"])
    c1 = float(st.sidebar.number_input("Coefficient x1", value=5.0))
    c2 = float(st.sidebar.number_input("Coefficient x2", value=4.0))
    obj_coeffs = [c1, c2]
    is_integer_default = False

    num_constraints = st.sidebar.slider("Nombre de contraintes", 1, 5, 2)
    for i in range(num_constraints):
        col_a, col_b, col_c = st.sidebar.columns(3)
        a1_val = float(col_a.number_input(f"a1_{i+1}", value=1.0, key=f"a1_{i}"))
        a2_val = float(col_b.number_input(f"a2_{i+1}", value=1.0, key=f"a2_{i}"))
        ctype = col_c.selectbox("Type", ["<=", ">=", "="], key=f"type_{i}")
        b_val = float(
            st.sidebar.number_input(f"Limite b_{i+1}", value=10.0, key=f"b_{i}")
        )
        constraints.append({
            "label": f"Contrainte {i+1}",
            "coeffs": [a1_val, a2_val],
            "type": ctype,
            "b": b_val,
        })

# Option variables entières (MILP)
is_integer = st.sidebar.checkbox(
    "🔒 Forcer variables entières (MILP / IP)",
    value=is_integer_default,
    key="milp_toggle",
)


# --- MOTEUR DE RÉSOLUTION PuLP ---
def solve_general_lp(var_list, c_list, obj_type, constraints_list, is_int):
    sense = pulp.LpMaximize if obj_type == "Max" else pulp.LpMinimize
    prob = pulp.LpProblem("General_LP", sense)

    cat = pulp.LpInteger if is_int else pulp.LpContinuous
    lp_vars = {v: pulp.LpVariable(v, 0.0, None, cat) for v in var_list}

    prob += (
        pulp.lpSum([
            c_list[i] * lp_vars[var_list[i]] for i in range(len(var_list))
        ]),
        "Objective",
    )

    for c in constraints_list:
        lhs = pulp.lpSum(
            [c["coeffs"][i] * lp_vars[var_list[i]] for i in range(len(var_list))]
        )
        if c["type"] == "<=":
            prob += (lhs <= c["b"], c["label"])
        elif c["type"] == ">=":
            prob += (lhs >= c["b"], c["label"])
        else:
            prob += (lhs == c["b"], c["label"])

    prob.solve(pulp.PULP_CBC_CMD(msg=False))

    status_str = pulp.LpStatus[prob.status]
    sol_values = {
        v: (pulp.value(lp_vars[v]) if pulp.value(lp_vars[v]) is not None else 0.0)
        for v in var_list
    }
    sol_z = (
        pulp.value(prob.objective) if pulp.value(prob.objective) is not None else 0.0
    )

    sensitivity_data = []
    for c in constraints_list:
        lbl = c["label"]
        lhs_val = sum([
            c["coeffs"][i] * sol_values[var_list[i]] for i in range(len(var_list))
        ])
        slack = c["b"] - lhs_val if c["type"] == "<=" else lhs_val - c["b"]

        shadow_price = 0.0
        if not is_int and lbl in prob.constraints:
            try:
                sp = prob.constraints[lbl].pi
                if sp is not None:
                    shadow_price = sp
            except Exception:
                shadow_price = 0.0

        sensitivity_data.append({
            "Contrainte": lbl,
            "Consommation": round(lhs_val, 2),
            "Limite (b)": c["b"],
            "Écart (Slack)": round(abs(slack), 2),
            "Statut": (
                "Saturée (Goulot)" if abs(slack) < 1e-4 else "Non-saturée"
            ),
            "Prix d'Ombre (Dual)": round(shadow_price, 4),
        })

    return sol_values, sol_z, sensitivity_data, status_str


# Exécution de la solution
sol_vars, z_opt, sens_df, solve_status = solve_general_lp(
    var_names, obj_coeffs, objective_type, constraints, is_integer
)

# --- AFFICHAGE DES RÉSULTATS ---
st.subheader(f"📊 {prob_title}")

if solve_status != "Optimal":
    st.warning(f"⚠️ Statut du solveur : {solve_status}")

# Métriques synthétiques
num_metrics = min(len(var_names) + 1, 5)
cols = st.columns(num_metrics)
cols[0].metric(f"Valeur Z ({objective_type})", f"{z_opt:,.2f} DTN")
for idx, vname in enumerate(var_names[: num_metrics - 1]):
    cols[idx + 1].metric(f"{vname}", f"{sol_vars[vname]:,.2f}")

tab_visu, tab_sens, tab_code = st.tabs([
    "📈 Visualisation Graphique",
    "🔍 Analyse de Sensibilité & Dualité",
    "🐍 Code Python PuLP",
])

with tab_visu:
    if len(var_names) == 2:
        st.markdown("#### Représentation Graphique de la Région Admissible (2D)")
        fig = go.Figure()

        x1_opt = sol_vars[var_names[0]]
        x2_opt = sol_vars[var_names[1]]
        max_range = max(float(x1_opt) * 1.8, float(x2_opt) * 1.8, 50.0)
        x_vals = np.linspace(0, max_range, 300)

        for c in constraints:
            a1_f = float(c["coeffs"][0])
            a2_f = float(c["coeffs"][1])
            b_f = float(c["b"])
            if a2_f != 0:
                y_line = np.maximum(0, (b_f - a1_f * x_vals) / a2_f)
                fig.add_trace(
                    go.Scatter(
                        x=x_vals,
                        y=y_line,
                        mode="lines",
                        name=f"{c['label']} ({a1_f}x1 + {a2_f}x2 = {b_f})",
                    )
                )
            else:
                fig.add_vline(
                    x=b_f / a1_f, line_dash="dash", annotation_text=c["label"]
                )

        fig.add_trace(
            go.Scatter(
                x=[x1_opt],
                y=[x2_opt],
                mode="markers+text",
                marker=dict(color="#6B1D2F", size=14, symbol="star"),
                text=[f" Optimum ({x1_opt:.1f}, {x2_opt:.1f})"],
                textposition="top right",
                name="Solution Optimale",
            )
        )
        fig.update_layout(
            xaxis_title=var_names[0], yaxis_title=var_names[1], height=500
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.markdown(
            f"#### Allocation Optimale des Variables ({len(var_names)} Variables)"
        )
        df_bars = pd.DataFrame({
            "Variable": list(sol_vars.keys()),
            "Valeur Optimale": list(sol_vars.values()),
        })
        fig = go.Figure(
            go.Bar(
                x=df_bars["Variable"],
                y=df_bars["Valeur Optimale"],
                marker_color="#6B1D2F",
                text=df_bars["Valeur Optimale"],
                textposition="auto",
            )
        )
        fig.update_layout(
            xaxis_title="Variables de Décision",
            yaxis_title="Quantité Optimale",
            height=480,
        )
        st.plotly_chart(fig, use_container_width=True)

with tab_sens:
    st.markdown("#### Tableau Récapitulatif des Contraintes et Prix d'Ombre")
    st.dataframe(pd.DataFrame(sens_df), use_container_width=True)

with tab_code:
    st.markdown("#### Code Source Auto-Généré pour ce Problème")
    st.code(
        f"""import pulp

prob = pulp.LpProblem("Optimization", pulp.Lp{'Maximize' if objective_type=='Max' else 'Minimize'})
vars = {{v: pulp.LpVariable(v, 0, None, pulp.Lp{'Integer' if is_integer else 'Continuous'}) for v in {var_names}}}
prob += pulp.lpSum([{obj_coeffs}[i] * vars[{var_names}[i]] for i in range(len({var_names}))])

# Executed solution
Z = {z_opt}
prob.solve()
""",
        language="python",
    )
