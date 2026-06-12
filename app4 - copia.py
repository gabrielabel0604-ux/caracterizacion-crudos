import streamlit as st
import math
import matplotlib.pyplot as plt
import pandas as pd

# 1. Configuración de página con icono
st.set_page_config(
    page_title="Caracterización",
    layout="wide"
)

# 2. Estilos CSS mejorados para un aspecto más profesional y limpio
st.markdown("""
    <style>
    .result-box {
        background: linear-gradient(145deg, #ffffff, #f0f2f6);
        padding: 20px;
        border-radius: 12px;
        border-left: 6px solid #005b96;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        margin-bottom: 20px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .result-box:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.1);
    }
    .result-title {
        font-size: 13px;
        color: #6c757d;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
        font-weight: 600;
    }
    .result-value {
        font-size: 28px;
        font-weight: 800;
        color: #1f2937;
    }
    /* Estilo sutil para los encabezados */
    h1, h2, h3 {
        color: #111827;
    }
    </style>
""", unsafe_allow_html=True)

st.title("Caracterización API y Propiedades del Petróleo")
st.divider()

API_MAYA = 22.2
API_ISTMO = 33.3
API_OLMECA = 39.8

st.sidebar.header("Menú de Cálculos")
opcion = st.sidebar.selectbox(
    "Seleccione una propiedad:",
    [
    "0. Mezcla de Crudos y Curva ASTM D86",
    "1. Average Boiling Points D86",
    "2. Average Boiling Points D2887",
    "3. Molecular Weight (MeABP + SG)",
    "4. Molecular Weight (Viscosity + SG)",
    "5. Watson K",
    "6. PNA Composition",
    "7. Flash Point",
    "8. Pour Point",
    "9. Aniline Point",
    "10. Smoke Point",
    "11. Freezing Point",
    "12. Cloud Point"
    ]
)

def mostrar_resultado(label, valor, unidad=""):
    st.markdown(f"""
    <div class="result-box" style="max-width: 100%;">
        <div class="result-title">{label}</div>
        <div class="result-value">{valor:.2f} <span style="font-size: 16px; color: #6c757d; font-weight: 500;">{unidad}</span></div>
    </div>
    """, unsafe_allow_html=True)

if opcion.startswith("0."):

    st.header("Mezcla de Crudos")

    c1, c2, c3 = st.columns(3)

    with c1:
        maya = st.number_input("% Maya", 0.0, 100.0, 40.0)

    with c2:
        istmo = st.number_input("% Istmo", 0.0, 100.0, 30.0)

    with c3:
        olmeca = st.number_input("% Olmeca", 0.0, 100.0, 30.0)

    total = maya + istmo + olmeca

    if total > 0:
        api_mezcla = (
            maya * API_MAYA +
            istmo * API_ISTMO +
            olmeca * API_OLMECA
        ) / total

        sg_mezcla = 141.5 / (api_mezcla + 131.5)

        st.subheader("Propiedades del Crudo")

        r1, r2 = st.columns(2)

        with r1:
            mostrar_resultado("Gravedad API", api_mezcla)

        with r2:
            mostrar_resultado("Specific Gravity (SG)", sg_mezcla)

        st.divider()

        st.header("Curva ASTM D86")
        
        # Agrupando los inputs en columnas para mejor distribución
        col_t1, col_t2, col_t3 = st.columns(3)
        with col_t1:
            ibp = st.number_input("IBP (°F)", 100.0)
            t10a = st.number_input("T10 ASTM (°F)", 150.0)
            t30a = st.number_input("T30 ASTM (°F)", 250.0)
        with col_t2:
            t50a = st.number_input("T50 ASTM (°F)", 350.0)
            t70a = st.number_input("T70 ASTM (°F)", 450.0)
        with col_t3:
            t90a = st.number_input("T90 ASTM (°F)", 550.0)
            fbp = st.number_input("FBP (°F)", 650.0)

        x = [0, 10, 30, 50, 70, 90, 100]
        y = [ibp, t10a, t30a, t50a, t70a, t90a, fbp]

        # Estilización de la gráfica Matplotlib
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(x, y, marker="D", linestyle='-', color='#005b96', linewidth=2.5, markersize=7)
        ax.set_xlabel("% Destilado", fontweight='bold', color='#495057')
        ax.set_ylabel("Temperatura (°F)", fontweight='bold', color='#495057')
        ax.set_title("Curva de Destilación ASTM D86", fontweight='bold', color='#1f2937', pad=15)
        
        # Limpieza visual de la gráfica
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#ced4da')
        ax.spines['bottom'].set_color('#ced4da')

        st.pyplot(fig)

        # Cálculos originales
        tv = (t10a + t30a + t50a + t70a + t90a) / 5
        sl = (t90a - t10a) / 80

        d1 = math.exp(-3.062123 - 0.01829 * (tv - 32.0)**0.6667 + 4.45818 * sl**0.25)
        d2 = math.exp(-0.56379 - 0.007981 * (tv - 32.0)**0.6667 + 3.04729 * sl**0.333)
        d3 = math.exp(-0.23589 - 0.06906 * (tv - 32.0)**0.45 + 1.8858 * sl**0.45)
        d4 = math.exp(-0.94402 - 0.00865 * (tv - 32.0)**0.6667 + 2.99791 * sl**0.333)

        vabp = tv
        wabp = tv + d1
        mabp = tv - d2
        cabp = tv - d3
        meabp = tv - d4

        st.subheader("Puntos de Ebullición Promedio (Average Boiling Points)")

        c1, c2, c3, c4, c5 = st.columns(5)

        with c1:
            mostrar_resultado("VABP", vabp, "°F")
        with c2:
            mostrar_resultado("WABP", wabp, "°F")
        with c3:
            mostrar_resultado("MABP", mabp, "°F")
        with c4:
            mostrar_resultado("CABP", cabp, "°F")
        with c5:
            mostrar_resultado("MeABP", meabp, "°F")

# 1. Average Boiling Points D86
if opcion.startswith("1."):
    st.header("Average Boiling Points D86")
    col1, col2 = st.columns(2)
    with col1:
        t10 = st.number_input("T10 (°F):", value=150.0)
        t30 = st.number_input("T30 (°F):", value=250.0)
        t50 = st.number_input("T50 (°F):", value=350.0)
    with col2:
        t70 = st.number_input("T70 (°F):", value=450.0)
        t90 = st.number_input("T90 (°F):", value=550.0)
    
    if st.button("Calcular Propiedades D86", type="primary"):
        tv = (t10 + t30 + t50 + t70 + t90) / 5.0
        sl = (t90 - t10) / 80.0
        d1 = math.exp(-3.062123 - 0.01829 * (tv - 32.0)**0.6667 + 4.45818 * sl**0.25)
        d2 = math.exp(-0.56379 - 0.007981 * (tv - 32.0)**0.6667 + 3.04729 * sl**0.333)
        d3 = math.exp(-0.23589 - 0.06906 * (tv - 32.0)**0.45 + 1.8858 * sl**0.45)
        d4 = math.exp(-0.94402 - 0.00865 * (tv - 32.0)**0.6667 + 2.99791 * sl**0.333)
        
        st.divider()
        st.subheader("Resultados")
        res_col1, res_col2, res_col3, res_col4, res_col5 = st.columns(5)
        with res_col1: mostrar_resultado("VABP", tv, "°F")
        with res_col2: mostrar_resultado("WABP", tv + d1, "°F")
        with res_col3: mostrar_resultado("MABP", tv - d2, "°F")
        with res_col4: mostrar_resultado("CABP", tv - d3, "°F")
        with res_col5: mostrar_resultado("MeABP", tv - d4, "°F")

# 2. Average Boiling Points D2887
elif opcion.startswith("2."):
    st.header("Average Boiling Points D2887")
    col1, col2, col3 = st.columns(3)
    with col1:
        tibp = st.number_input("Tibp (°F):", value=100.0)
        t5 = st.number_input("T5 (°F):", value=120.0)
        t10 = st.number_input("T10 (°F):", value=150.0)
    with col2:
        t30 = st.number_input("T30 (°F):", value=250.0)
        t50 = st.number_input("T50 (°F):", value=350.0)
        t70 = st.number_input("T70 (°F):", value=450.0)
    with col3:
        t90 = st.number_input("T90 (°F):", value=550.0)
        t95 = st.number_input("T95 (°F):", value=580.0)
        tfbp = st.number_input("Tfbp (°F):", value=650.0)
        
    if st.button("Calcular Propiedades D2887", type="primary"):
        wabp = 0.015*(tibp+tfbp) + 0.051*(t5+t95) + 0.116*(t10+t90) + 0.212*(t30+t50+t70)
        s = (t90 - t10) / 80.0
        meabp = wabp - 1.675 * (s**1.83)
        cabp = wabp - 0.795 * (s**1.83)
        mabp = wabp - 2.555 * (s**1.83)
        vabp = wabp - 0.396 * (s**1.83)
        
        st.divider()
        st.subheader("Resultados")
        res_col1, res_col2, res_col3, res_col4, res_col5 = st.columns(5)
        with res_col1: mostrar_resultado("WABP", wabp, "°F")
        with res_col2: mostrar_resultado("MeABP", meabp, "°F")
        with res_col3: mostrar_resultado("CABP", cabp, "°F")
        with res_col4: mostrar_resultado("MABP", mabp, "°F")
        with res_col5: mostrar_resultado("VABP", vabp, "°F")

# 3. Molecular Weight (MeABP + SG)
elif opcion.startswith("3."):
    st.header("Molecular Weight (MeABP + SG)")
    col1, col2 = st.columns(2)
    with col1:
        meabpF = st.number_input("MeABP (°F):", value=350.0)
    with col2:
        sg = st.number_input("Specific Gravity (60/60°F):", value=0.8200, format="%.4f")
        
    if st.button("Calcular Peso Molecular", type="primary"):
        meabpR = meabpF + 459.67
        mw = 20.486 * math.exp(1.165e-4 * meabpR - 7.78712 * sg + 1.1582e-3 * meabpR * sg) * (meabpR**1.26007) * (sg**4.98308)
        st.divider()
        mostrar_resultado("Molecular Weight (MW)", mw, "g/mol")

# 4. Molecular Weight (Viscosity + SG)
elif opcion.startswith("4."):
    st.header("Molecular Weight (Viscosity + SG)")
    col1, col2, col3 = st.columns(3)
    with col1:
        v100 = st.number_input("Viscosity at 100°F (cSt):", value=3.0)
    with col2:
        v210 = st.number_input("Viscosity at 210°F (cSt):", value=1.2)
    with col3:
        sg = st.number_input("Specific Gravity:", value=0.8500, format="%.4f")
        
    if st.button("Calcular Peso Molecular (Viscosidad)", type="primary"):
        mw = 223.56 * (v100**(-(1.2435 + 1.1228 * sg))) * (v210**(3.4758 - 3.038 * sg)) * (sg**(-0.6665))
        st.divider()
        mostrar_resultado("Molecular Weight (MW)", mw, "g/mol")

# 5. Watson K
elif opcion.startswith("5."):
    st.header("Watson K Factor")
    col1, col2 = st.columns(2)
    with col1:
        meabpF = st.number_input("MeABP (°F):", value=350.0)
    with col2:
        sg = st.number_input("Specific Gravity:", value=0.8200, format="%.4f")
        
    if st.button("Calcular Factor K", type="primary"):
        k = ((meabpF + 459.67)**(1.0 / 3.0)) / sg
        st.divider()
        mostrar_resultado("Watson K Factor", k)

# 6. PNA Composition
elif opcion.startswith("6."):
    st.header("PNA Composition")
    col1, col2 = st.columns(2)
    with col1:
        mw = st.number_input("Molecular Weight:", value=150.0)
        n = st.number_input("Refractive Index (n):", value=1.4500, format="%.4f")
        d = st.number_input("Density d20 (g/cm³):", value=0.8000, format="%.4f")
    with col2:
        sg = st.number_input("Specific Gravity:", value=0.8200, format="%.4f")
        v100 = st.number_input("Viscosity at 100°F (cSt):", value=2.5)
        
    if st.button("Calcular Composición PNA", type="primary"):
        ri = n - d / 2.0
        vgf = -1.816 + 3.484 * sg - 0.1156 * math.log(v100)
        
        if mw < 200.0:
            a, b, c = -13.359, 14.4591, -1.41344
            dd, e, f = 23.9825, -23.333, 0.81517
            g, h, i = -9.6235, 8.8739, 0.59827
        else:
            a, b, c = 2.5737, 1.0133, -3.573
            dd, e, f = 2.464, -3.6701, 1.96312
            g, h, i = -4.0377, 2.6568, 1.60988
            
        xp = a + b * ri + c * vgf
        xn = dd + e * ri + f * vgf
        xa = g + h * ri + i * vgf
        
        st.divider()
        st.subheader("Resultados")
        res_col1, res_col2, res_col3 = st.columns(3)
        with res_col1: mostrar_resultado("Paraffins (P)", xp, "%")
        with res_col2: mostrar_resultado("Naphthenes (N)", xn, "%")
        with res_col3: mostrar_resultado("Aromatics (A)", xa, "%")

# 7. Flash Point
elif opcion.startswith("7."):
    st.header("Flash Point")
    col1, col2 = st.columns(2)
    with col1:
        meabp = st.number_input("MeABP (°F):", value=350.0)
    with col2:
        sg = st.number_input("Specific Gravity:", value=0.8200, format="%.4f")
        
    if st.button("Calcular Flash Point", type="primary"):
        fp = 0.69 * meabp - 118.2 * sg - 50.0
        st.divider()
        mostrar_resultado("Flash Point", fp, "°F")

# 8. Pour Point
elif opcion.startswith("8."):
    st.header("Pour Point")
    col1, col2 = st.columns(2)
    with col1:
        mw = st.number_input("Molecular Weight:", value=150.0)
    with col2:
        sg = st.number_input("Specific Gravity:", value=0.8200, format="%.4f")
        
    if st.button("Calcular Pour Point", type="primary"):
        pp = -80.0 + 0.15 * mw + 50.0 * (sg - 0.8)
        st.divider()
        mostrar_resultado("Pour Point", pp, "°F")

# 9. Aniline Point
elif opcion.startswith("9."):
    st.header("Aniline Point")
    col1, col2 = st.columns(2)
    with col1:
        k = st.number_input("Watson K:", value=12.0)
    with col2:
        meabp = st.number_input("MeABP (°F):", value=350.0)
        
    if st.button("Calcular Aniline Point", type="primary"):
        ap = -1256.4 + 107.8 * k + 0.0128 * meabp
        st.divider()
        mostrar_resultado("Aniline Point", ap, "°F")

# 10. Smoke Point
elif opcion.startswith("10."):
    st.header("Smoke Point")
    col1, col2 = st.columns(2)
    with col1:
        k = st.number_input("Watson K:", value=12.0)
    with col2:
        meabp = st.number_input("MeABP (°F):", value=350.0)
        
    if st.button("Calcular Smoke Point", type="primary"):
        sp = math.exp(-1.028 + 0.474 * k - 0.00168 * meabp)
        st.divider()
        mostrar_resultado("Smoke Point", sp, "mm")

# 11. Freezing Point
elif opcion.startswith("11."):
    st.header("Freezing Point")
    col1, col2 = st.columns(2)
    with col1:
        meabp = st.number_input("MeABP (°F):", value=350.0)
    with col2:
        sg = st.number_input("Specific Gravity:", value=0.8200, format="%.4f")
        
    if st.button("Calcular Freezing Point", type="primary"):
        fp = -2390.42 + 182.7 * sg + 2.46 * meabp
        st.divider()
        mostrar_resultado("Freezing Point", fp, "°F")

# 12. Cloud Point
elif opcion.startswith("12."):
    st.header("Cloud Point")
    col1, col2 = st.columns(2)
    with col1:
        meabp = st.number_input("MeABP (°F):", value=350.0)
    with col2:
        sg = st.number_input("Specific Gravity:", value=0.8200, format="%.4f")
        
    if st.button("Calcular Cloud Point", type="primary"):
        cp = -120.0 + 0.20 * meabp + 40.0 * (sg - 0.8)
        st.divider()
        mostrar_resultado("Cloud Point", cp, "°F")