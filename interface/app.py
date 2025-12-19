import streamlit as st
import pandas as pd
import plotly.graph_objects as go

def render_dashboard(pdi_data, history_df, alerts):
    st.set_page_config(layout="wide", page_title="Sovereign Portfolio")
    
    st.title("🛡️ Sovereign Portfolio Analytics")
    
    # KPI Row
    col1, col2, col3 = st.columns(3)
    pdi_val = pdi_data['PDI']
    
    color = "green"
    if pdi_val > 0.18: color = "orange"
    if pdi_val > 0.20: color = "red"
    
    col1.metric("PDI Soberano (Risco)", f"{pdi_val:.2%}", delta_color="inverse")
    col2.metric("Status", alerts)
    col3.metric("Drawdown Atual", f"{pdi_data['components']['current']:.2%}")

    # Gauge Chart
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = pdi_val * 100,
        title = {'text': "PDI Meter"},
        gauge = {
            'axis': {'range': [0, 25]},
            'bar': {'color': color},
            'steps': [
                {'range': [0, 18], 'color': "lightgray"},
                {'range': [18, 20], 'color': "yellow"},
                {'range': [20, 25], 'color': "red"}],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': 20}})) # 20% Hard Limit
    
    st.plotly_chart(fig_gauge)
    
    # Histórico
    st.subheader("Crescimento Real vs Nominal (BRL)")
    st.line_chart(history_df)
    
    # Logs ML
    st.subheader("🤖 Neural Net Logs")
    st.text("Pesos adaptados: Rolling 12m aumentada devido à volatilidade recente.")

if __name__ == "__main__":
    # Mock data para rodar interface sem o backend completo
    mock_pdi = {'PDI': 0.12, 'components': {'current': 0.05}}
    mock_df = pd.DataFrame(np.random.randn(100, 2), columns=['Nominal', 'Real']).cumsum()
    render_dashboard(mock_pdi, mock_df, "OK")