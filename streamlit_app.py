
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

st.set_page_config(page_title="Campo Elétrico — Carga Pontual", layout="wide")

st.title("Cálculo do Campo Elétrico de uma Carga Pontual")

with st.sidebar:
    st.header("Parâmetros da Carga e Ponto de Observação")
    q = st.text_input("q (C)", value="1e-6")
    k = st.text_input("k (N·m²/C²)", value="9e9")
    px = st.text_input("x (m) - Ponto de observação", value="0.5")
    py = st.text_input("y (m) - Ponto de observação", value="0")
    pz = st.text_input("z (m) - Ponto de observação", value="0")
    show_plot = st.checkbox("Mostrar gráfico 3D (campo no grid)", value=True)
    calc_button = st.button("Calcular Campo")

# posição fixa da carga (origem)
qx, qy, qz = 0.0, 0.0, 0.0

def campo_eletrico_ponto(q, k, px, py, pz, qx=0, qy=0, qz=0):
    # aceita px,py,pz escalares ou arrays numpy
    dx = px - qx
    dy = py - qy
    dz = pz - qz
    r = np.sqrt(dx**2 + dy**2 + dz**2)
    # evita divisão por zero: onde r == 0, colocamos nan
    r_safe = np.where(r == 0, np.nan, r)
    Ex = k * q * dx / (r_safe**3)
    Ey = k * q * dy / (r_safe**3)
    Ez = k * q * dz / (r_safe**3)
    return Ex, Ey, Ez, r_safe

def parse_float(s, default=0.0):
    try:
        return float(s)
    except Exception:
        # permite notação científica com 'e' e strings estranhas
        try:
            return float(s.replace(",", "."))
        except Exception:
            return default

if calc_button:
    # parse values
    qv = parse_float(q, 1e-6)
    kv = parse_float(k, 9e9)
    pxv = parse_float(px, 0.5)
    pyv = parse_float(py, 0.0)
    pzv = parse_float(pz, 0.0)

    Ex, Ey, Ez, r = campo_eletrico_ponto(qv, kv, np.array([pxv]), np.array([pyv]), np.array([pzv]), qx, qy, qz)
    modulo = np.sqrt(Ex**2 + Ey**2 + Ez**2)

    st.subheader("Resultado no ponto de observação")
    if np.isnan(modulo[0]):
        st.error("O ponto de observação coincide com a posição da carga (divisão por zero).")
    else:
        st.write(f"E = ({Ex[0]:.3e}, {Ey[0]:.3e}, {Ez[0]:.3e}) N/C")
        st.write(f"|E| = {modulo[0]:.3e} N/C")

    # mostrar gráfico 3D
    if show_plot:
        st.subheader("Campo elétrico em um grid 3D (vetores)")
        # parâmetros do grid
        limite = 1.0
        num_pontos = 7
        eixo = np.linspace(-limite, limite, num_pontos)
        X, Y, Z = np.meshgrid(eixo, eixo, eixo)
        Exg, Eyg, Ezg, rg = campo_eletrico_ponto(qv, kv, X, Y, Z, qx, qy, qz)

        # reduz o número de vetores para visualização
        passo = 2
        Xs = X[::passo, ::passo, ::passo]
        Ys = Y[::passo, ::passo, ::passo]
        Zs = Z[::passo, ::passo, ::passo]
        Exs = Exg[::passo, ::passo, ::passo]
        Eys = Eyg[::passo, ::passo, ::passo]
        Ezs = Ezg[::passo, ::passo, ::passo]

        fig = plt.figure(figsize=(8, 6))
        ax = fig.add_subplot(111, projection='3d')
        # normalizar vetores para melhor visualização (mantendo direção)
        magn = np.sqrt(Exs**2 + Eys**2 + Ezs**2)
        magn_safe = np.where(np.isnan(magn) | (magn == 0), 1, magn)
        ax.quiver(Xs, Ys, Zs, Exs/magn_safe, Eys/magn_safe, Ezs/magn_safe, length=0.3, normalize=False)

        # destaque para a carga
        ax.scatter([qx], [qy], [qz], color='red', s=80, label='Carga q')
        ax.set_xlabel('X (m)')
        ax.set_ylabel('Y (m)')
        ax.set_zlabel('Z (m)')
        ax.set_title('Campo Elétrico (direção dos vetores)')
        ax.legend()

        st.pyplot(fig)
else:
    st.info("Preencha os parâmetros à esquerda e clique em 'Calcular Campo'.")
