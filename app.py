
import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations,
    implicit_multiplication_application, convert_xor
)

st.set_page_config(
    page_title="MathSolver Pro X",
    page_icon="∑",
    layout="centered"
)

st.title("∑ MathSolver Pro X")
st.caption("Advanced Symbolic Mathematics Engine")

x, y, z = sp.symbols("x y z")

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor
)

LOCAL = {
    "x": x, "y": y, "z": z,
    "pi": sp.pi, "E": sp.E,
    "sin": sp.sin, "cos": sp.cos,
    "tan": sp.tan, "sqrt": sp.sqrt,
    "log": sp.log, "ln": sp.log,
    "exp": sp.exp
}

def parse_math(text):
    return parse_expr(
        text,
        local_dict=LOCAL,
        transformations=TRANSFORMATIONS
    )

def parse_equation(text):
    if "=" in text:
        left, right = text.split("=", 1)
        return sp.Eq(parse_math(left), parse_math(right))
    return sp.Eq(parse_math(text), 0)

operation = st.selectbox(
    "Choisir une opération",
    [
        "Résolution d'équations",
        "Factorisation",
        "Simplification",
        "Développement",
        "Dérivée",
        "Intégrale",
        "Limite"
    ]
)

variable_name = st.selectbox(
    "Variable",
    ["x", "y", "z"]
)

variable = LOCAL[variable_name]

if operation == "Résolution d'équations":
    raw = st.text_area(
        "Équation(s) — une équation par ligne",
        "x^2 - 5*x + 6 = 0"
    )
else:
    raw = st.text_area(
        "Expression mathématique",
        "x^2 - 5*x + 6"
    )

if operation == "Limite":
    point = st.text_input("Point d'approche", "0")

if st.button("Résoudre", type="primary"):

    try:
        with st.spinner("Calcul en cours..."):

            st.subheader("Analyse mathématique")

            if operation == "Résolution d'équations":

                equations = [
                    parse_equation(line.strip())
                    for line in raw.splitlines()
                    if line.strip()
                ]

                variables = sorted(
                    set().union(
                        *(eq.free_symbols for eq in equations)
                    ),
                    key=lambda v: v.name
                )

                st.markdown("### Équations données")

                for eq in equations:
                    st.latex(sp.latex(eq))

                st.markdown("### Étapes de résolution")

                if len(equations) == 1 and len(variables) == 1:
                    v = variables[0]
                    expr = sp.expand(
                        equations[0].lhs - equations[0].rhs
                    )

                    st.write("1. Mise sous forme standard :")
                    st.latex(sp.latex(expr) + "=0")

                    try:
                        poly = sp.Poly(expr, v)

                        if poly.degree() == 1:
                            a, b = poly.all_coeffs()

                            st.write("2. Isolation de l'inconnue :")
                            st.latex(
                                sp.latex(v) + "=" + sp.latex(-b/a)
                            )

                        elif poly.degree() == 2:
                            a, b, c = poly.all_coeffs()
                            delta = sp.simplify(b**2 - 4*a*c)

                            st.write("2. Identification des coefficients")
                            st.latex(
                                f"a={sp.latex(a)}, "
                                f"b={sp.latex(b)}, "
                                f"c={sp.latex(c)}"
                            )

                            st.write("3. Calcul du discriminant")
                            st.latex(
                                r"\Delta=b^2-4ac="
                                + sp.latex(delta)
                            )

                            st.write("4. Formule quadratique")
                            st.latex(
                                r"x=\frac{-b\pm\sqrt{\Delta}}{2a}"
                            )

                    except sp.PolynomialError:
                        st.write(
                            "Utilisation du moteur symbolique général."
                        )

                st.markdown("### Solutions")

                solutions = sp.solve(
                    equations, variables, dict=True
                )

                if solutions:
                    for i, solution in enumerate(solutions, 1):
                        st.write(f"Solution {i}")

                        for v, value in solution.items():
                            st.latex(
                                sp.latex(v) + "=" +
                                sp.latex(value)
                            )

                        st.write("Vérification par substitution :")

                        for eq in equations:
                            check = sp.simplify(
                                (eq.lhs - eq.rhs).subs(solution)
                            )
                            st.latex(sp.latex(check) + "=0")

                else:
                    st.warning("Aucune solution explicite trouvée.")

            else:
                expr = parse_math(raw)

                st.write("Expression initiale :")
                st.latex(sp.latex(expr))

                if operation == "Factorisation":
                    answer = sp.factor(expr)

                elif operation == "Simplification":
                    answer = sp.simplify(expr)

                elif operation == "Développement":
                    answer = sp.expand(expr)

                elif operation == "Dérivée":
                    answer = sp.diff(expr, variable)

                elif operation == "Intégrale":
                    answer = sp.integrate(expr, variable)

                elif operation == "Limite":
                    target = parse_math(point)
                    answer = sp.limit(expr, variable, target)

                st.write("Résultat :")
                st.latex(sp.latex(answer))

                if operation == "Intégrale":
                    st.caption("C désigne la constante d'intégration.")

    except Exception as error:
        st.error(f"Erreur de calcul : {error}")
