import pandas as pd, numpy as np, datetime as dt
import streamlit as st

# === Cargar datos (usa el CSV que ya tienes en esta carpeta) ===
df = pd.read_csv("dataset_tomates_con_meteorologia_final.csv", sep=";", encoding="utf-8-sig")
df = df.dropna(subset=["Precio"])
df["Año"] = pd.to_numeric(df["Año"], errors="coerce").astype("Int64")
df["Semana"] = pd.to_numeric(df["Semana"], errors="coerce").astype("Int64")
df = df.dropna(subset=["Año","Semana"])
df["Precio"] = pd.to_numeric(df["Precio"], errors="coerce")

MESES = {"January":"enero","February":"febrero","March":"marzo","April":"abril","May":"mayo","June":"junio",
         "July":"julio","August":"agosto","September":"septiembre","October":"octubre","November":"noviembre","December":"diciembre"}

def fecha_de_extremo(sdf, tipo="min"):
    fila = sdf.nsmallest(1,"Precio").iloc[0] if tipo=="min" else sdf.nlargest(1,"Precio").iloc[0]
    y, w = int(fila["Año"]), int(fila["Semana"])
    mes_en = dt.datetime.strptime(f"{y}-{w}-1", "%Y-%W-%w").strftime("%B")
    return MESES.get(mes_en, mes_en), y

st.set_page_config(page_title="Precios tomate Andalucía", layout="wide")
st.title("Buscador de estadísticas por variedad de tomate (Andalucía)")

variedad = st.selectbox("Selecciona una variedad:", sorted(df["Producto"].dropna().unique()))
df_v = df[df["Producto"]==variedad].copy()

if df_v.empty:
    st.warning("No hay datos para esa variedad.")
else:
    est = df_v["Precio"].describe()
    mes_min, anio_min = fecha_de_extremo(df_v, "min")
    mes_max, anio_max = fecha_de_extremo(df_v, "max")
    st.subheader(f"📊 Estadísticas para {variedad}")
    st.write(f"- Observaciones: {int(est['count'])}")
    st.write(f"- Media: {est['mean']:.2f} €/kg · Desv.típ.: {est['std']:.2f}")
    st.write(f"- Mínimo: {est['min']:.2f} €/kg ({mes_min} {anio_min})")
    st.write(f"- Mediana: {est['50%']:.2f} €/kg")
    st.write(f"- Máximo: {est['max']:.2f} €/kg ({mes_max} {anio_max})")

    st.subheader("Evolución media semanal (€/kg)")
    st.line_chart(df_v.groupby("Semana")["Precio"].mean())
