import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configuración y Carga de Datos
st.set_page_config(layout="wide", page_title="Dashboard Inteligencia Textil")

@st.cache_data # Esto ayuda a que el dashboard sea rápido
def cargar_datos():
    df = pd.read_csv('data_limpia_defectos.csv', encoding='latin1', sep=';')
    # Limpieza básica necesaria para los cálculos
    df['Desviacion_Rendimiento'] = df['Rendimiento_Taller'] - df['Rendimiento_teorico_proveedor']
    return df

df = cargar_datos()

st.title("📊 Dashboard de Control de Materia Prima")

# 2. Sidebar - Filtros
st.sidebar.header("Filtros de Control")
tipo_tela_seleccionada = st.sidebar.multiselect("Tipo de Tela", options=df['Tipo_Tela'].unique())

# Aplicar filtros al DataFrame
if tipo_tela_seleccionada:
    df_filtrado = df[df['Tipo_Tela'].isin(tipo_tela_seleccionada)]
else:
    df_filtrado = df

# 3. Tarjetas KPIs (basadas en datos filtrados)
col1, col2, col3 = st.columns(3)
col1.metric("Rollos Auditados", len(df_filtrado))
tasa_def = (df_filtrado['Estatus'] != 'Aprobado').mean() * 100
col2.metric("Tasa de Defectos", f"{tasa_def:.1f}%")
col3.metric("Desviación Promedio", f"{df_filtrado['Desviacion_Rendimiento'].mean():.2f} m/kg")

# 4. Gráficos
st.subheader("Análisis de Desviación de Rendimiento")
fig = px.scatter(df_filtrado, x='Rendimiento_teorico_proveedor', y='Rendimiento_Taller', color='Tipo_Tela')
st.plotly_chart(fig, use_container_width=True)

# 5. Pareto de Defectos (Añadido para mayor rigor industrial)
st.subheader("Pareto de Defectos")
df_def = df_filtrado[df_filtrado['Tipo_Defecto'] != 'Ninguno']
fig_pareto = px.bar(df_def['Tipo_Defecto'].value_counts().reset_index(), 
                    x='count', y='Tipo_Defecto', orientation='h')
st.plotly_chart(fig_pareto, use_container_width=True)