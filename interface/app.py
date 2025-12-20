import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from sqlalchemy import create_engine
from datetime import datetime, timedelta
import numpy as np

# Configuração da Página
st.set_page_config(
    page_title="Sovereign Portfolio | Risk Control",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Conexão com o Banco de Dados ---
DB_PATH = "sqlite:///portfolio.db"

@st.cache_data(ttl=60) # Cache de 60 segundos para não sobrecarregar o banco
def load_data():
    engine = create_engine(DB_PATH)
    try:
        query = "SELECT * FROM daily_metrics ORDER BY date ASC"
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        return pd.DataFrame()

# --- Funções de Visualização ---

def plot_performance_vs_drawdown(df):
    """Cria um gráfico duplo: Valor da Carteira (Linha) vs Drawdown (Área)"""
    fig = go.Figure()

    # Eixo Y1: Valor da Carteira
    fig.add_trace(go.Scatter(
        x=df['date'], y=df['portfolio_value_brl'],
        name="Patrimônio (BRL)",
        line=dict(color='#00CC96', width=2)
    ))

    # Eixo Y2: Drawdown (Área Vermelha)
    fig.add_trace(go.Scatter(
        x=df['date'], y=df['drawdown_current'] * -100, # Converter para % negativa
        name="Drawdown %",
        line=dict(color='#EF553B', width=1),
        fill='tozeroy',
        yaxis='y2'
    ))

    fig.update_layout(
        title="Performance vs. Risco (Underwater)",
        yaxis=dict(title="Patrimônio (BRL)"),
        yaxis2=dict(
            title="Drawdown (%)",
            overlaying='y',
            side='right',
            range=[-50, 0] # Fixo para melhor visualização
        ),
        legend=dict(x=0, y=1.1, orientation="h"),
        template="plotly_dark",
        height=400
    )
    return fig

def plot_volatility_regime(df):
    """Mostra a Volatilidade EWMA com coloração de regime"""
    fig = px.line(df, x='date', y='volatility_ewma', title="Volatilidade EWMA (Sensibilidade Alta)")
    
    # Adicionar zonas de perigo
    current_vol = df['volatility_ewma'].iloc[-1]
    fig.add_hrect(y0=0, y1=0.15, fillcolor="green", opacity=0.1, annotation_text="Calmo")
    fig.add_hrect(y0=0.15, y1=0.25, fillcolor="yellow", opacity=0.1, annotation_text="Atenção")
    fig.add_hrect(y0=0.25, y1=1.0, fillcolor="red", opacity=0.1, annotation_text="Crise")
    
    fig.update_layout(template="plotly_dark", height=300)
    return fig

# --- Interface Principal ---

def main():
    st.title("🛡️ Sovereign Risk Monitor")
    st.markdown("---")

    # Carregar Dados
    df = load_data()

    if df.empty:
        st.warning("⚠️ Banco de dados vazio. Execute o 'main.py' primeiro para gerar dados.")
        if st.button("Gerar Dados de Teste Agora"):
            # Pequeno hack para popular o DB via interface se estiver vazio
            from main import run_system
            with st.spinner('Rodando simulação de mercado...'):
                for _ in range(5): # Simula 5 dias
                    run_system() 
            st.rerun()
        return

    # Cálculos Recentes
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest
    
    # --- DASHBOARD HEADER (KPIs) ---
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Patrimônio Total", 
            f"R$ {latest['portfolio_value_brl']:,.2f}",
            delta=f"R$ {latest['portfolio_value_brl'] - prev['portfolio_value_brl']:,.2f}"
        )

    with col2:
        # PDI/Drawdown Invertido para cor (Vermelho se aumentar)
        dd_val = latest['drawdown_current'] * 100
        dd_delta = (latest['drawdown_current'] - prev['drawdown_current']) * 100
        st.metric("Drawdown Atual", f"{dd_val:.2f}%", delta=f"{-dd_delta:.2f}%", delta_color="inverse")

    with col3:
        vol_val = latest['volatility_ewma'] * 100
        st.metric("Volatilidade (EWMA)", f"{vol_val:.2f}%", f"{(vol_val - (prev['volatility_ewma']*100)):.2f}%", delta_color="inverse")

    with col4:
        # Sugestão da IA
        suggestion = latest['ml_suggestion']
        color = "green" if "Manter" in suggestion else "red"
        st.markdown(f"**Sugestão IA:**")
        st.markdown(f"<h3 style='color: {color}; margin:0'>{suggestion}</h3>", unsafe_allow_html=True)

    # --- ÁREA GRÁFICA ---
    
    st.markdown("### 📊 Raio-X do Portfólio")
    
    col_main, col_side = st.columns([2, 1])
    
    with col_main:
        # Gráfico Principal: PDI vs Retorno
        st.plotly_chart(plot_performance_vs_drawdown(df), use_container_width=True)
        
    with col_side:
        # Gráfico Auxiliar: Radar de Volatilidade
        st.plotly_chart(plot_volatility_regime(df), use_container_width=True)
        
        # Auditoria Rápida
        st.markdown("#### Histórico Recente")
        st.dataframe(
            df[['date', 'pdi_value', 'ml_suggestion']].sort_values('date', ascending=False).head(5),
            hide_index=True
        )

    # --- SIDEBAR DE CONTROLE ---
    st.sidebar.header("⚙️ Configurações")
    st.sidebar.markdown(f"**Última Atualização:** {latest['date']}")
    
    risk_level = st.sidebar.select_slider(
        "Apetite de Risco (Simulação)",
        options=["Conservador", "Moderado", "Agressivo"],
        value="Moderado"
    )
    
    if st.sidebar.button("🔄 Forçar Reanálise (Executar Pipeline)"):
        with st.spinner('Recalculando PDI e inferência de IA...'):
            from main import run_system
            run_system()
        st.success("Dados atualizados!")
        st.rerun()

if __name__ == "__main__":
    main()