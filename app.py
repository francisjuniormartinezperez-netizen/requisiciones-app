import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Requisición de Almacén", layout="centered")

st.title("Requisición de Almacén")
st.write("Sistema interno para cocina, bar y almacén.")

archivo_productos = "Maestro De Productos.xlsx"
archivo_requisiciones = "requisiciones.xlsx"

# -------------------------
# VERIFICAR ARCHIVO
# -------------------------
if not os.path.exists(archivo_productos):
    st.error("No encuentro el archivo Maestro De Productos.xlsx.")
    st.stop()

# -------------------------
# LEER EXCEL
# -------------------------
df_productos = pd.read_excel(archivo_productos)

# LIMPIAR NOMBRES DE COLUMNAS
df_productos.columns = df_productos.columns.str.strip()

# CORREGIR NOMBRES SI VIENEN MAL
df_productos = df_productos.rename(columns={
    "Prodcuto": "Producto",
    "Categoria": "Categoría",
    "categoria": "Categoría",
    "producto": "Producto"
})

# VALIDAR COLUMNAS
columnas_necesarias = ["Producto", "Categoría", "Estaciones"]

for columna in columnas_necesarias:
    if columna not in df_productos.columns:
        st.error(f"Falta la columna: {columna}")
        st.write("Columnas encontradas:", list(df_productos.columns))
        st.stop()

# LIMPIAR DATOS
df_productos["Producto"] = df_productos["Producto"].astype(str).str.strip()
df_productos["Categoría"] = df_productos["Categoría"].astype(str).str.strip()
df_productos["Estaciones"] = df_productos["Estaciones"].astype(str).str.strip()

# -------------------------
# SACAR ESTACIONES
# -------------------------
estaciones = sorted(set(
    est.strip().title()
    for lista in df_productos["Estaciones"]
    for est in lista.split(",")
    if est.strip() != ""
))

# -------------------------
# FORMULARIO
# -------------------------
estacion_seleccionada = st.selectbox("Selecciona la estación", estaciones)

solicitado_por = st.text_input("Solicitado por")
observacion = st.text_area("Observación general")

st.subheader("Productos disponibles")

# FILTRAR PRODUCTOS
df_filtrado = df_productos[
    df_productos["Estaciones"].str.contains(estacion_seleccionada, case=False, na=False)
]

cantidades = {}

# -------------------------
# MOSTRAR PRODUCTOS
# -------------------------
for categoria in sorted(df_filtrado["Categoría"].unique()):
    with st.expander(categoria):
        df_categoria = df_filtrado[df_filtrado["Categoría"] == categoria]

        for idx, row in df_categoria.iterrows():
            producto = row["Producto"]

            col1, col2 = st.columns([2, 1])

            with col1:
                cantidad = st.number_input(
                    producto,
                    min_value=0.0,
                    step=0.5,
                    key=f"{estacion_seleccionada}_{categoria}_{producto}_{idx}_cantidad"
                )

            with col2:
                unidad = st.selectbox(
                    "Unidad",
                    ["Unidad", "Libra", "Caja", "Paquete", "Botella", "Galón", "Funda"],
                    key=f"{estacion_seleccionada}_{categoria}_{producto}_{idx}_unidad"
                )

            if cantidad > 0:
                cantidades[f"{producto}_{idx}"] = {
                    "Producto": producto,
                    "Categoría": categoria,
                    "Cantidad": cantidad,
                    "Unidad": unidad
                }

st.divider()

# -------------------------
# GUARDAR
# -------------------------
if st.button("Enviar requisición"):
    if solicitado_por.strip() == "":
        st.error("Debes escribir quién solicita.")
    elif not cantidades:
        st.error("Debes colocar cantidad en al menos un producto.")
    else:
        registros = []

        for item in cantidades.values():
            registros.append({
                "Fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Estación": estacion_seleccionada,
                "Categoría": item["Categoría"],
                "Producto": item["Producto"],
                "Cantidad": item["Cantidad"],
                "Unidad": item["Unidad"],
                "Solicitado por": solicitado_por,
                "Observación": observacion
            })

        nuevo_df = pd.DataFrame(registros)

        if os.path.exists(archivo_requisiciones):
            df_existente = pd.read_excel(archivo_requisiciones)
            df_final = pd.concat([df_existente, nuevo_df], ignore_index=True)
        else:
            df_final = nuevo_df

        df_final.to_excel(archivo_requisiciones, index=False)

        st.success("Requisición enviada correctamente.")

st.divider()
st.subheader("Requisiciones registradas hoy")

if os.path.exists(archivo_requisiciones):
    df_req = pd.read_excel(archivo_requisiciones)
    hoy = datetime.now().strftime("%Y-%m-%d")
    df_hoy = df_req[df_req["Fecha"].astype(str).str.contains(hoy)]
    st.dataframe(df_hoy, use_container_width=True)
else:
    st.info("Todavía no hay requisiciones guardadas.")