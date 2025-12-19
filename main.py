import pandas as pd
import numpy as np
from datetime import datetime

from config.settings import settings
from data.factory import DataFactory
from data.persistence import DatabaseManager
from core.risk_engine import PDICalculator
from core.volatility import VolatilityEngine
from core.neural_net import AdaptiveRiskML
from utils.observer import RiskMonitor, ConsoleAlert

def run_system():
    # 1. Inicialização de Infraestrutura
    db = DatabaseManager() # Cria/Conecta ao DB
    monitor = RiskMonitor()
    monitor.attach(ConsoleAlert())
    
    ml_brain = AdaptiveRiskML()
    vol_engine = VolatilityEngine()
    
    print(f"[{datetime.now()}] --- INICIANDO CICLO DE ANÁLISE ---")

    # 2. Ingestão de Dados
    # (Simulação de dados reais para o exemplo funcionar imediatamente)
    dates = pd.date_range("2023-01-01", "2023-12-31")
    # Simula um ativo com tendência de alta e um choque no final
    prices = np.cumprod(1 + np.random.normal(0.0005, 0.01, len(dates))) 
    prices[-10:] = prices[-10:] * 0.95 # Queda recente de 5%
    portfolio_series = pd.Series(prices, index=dates)
    
    # Converter para BRL (Simulado)
    usd_brl = 5.0
    portfolio_brl = portfolio_series * usd_brl

    # 3. Engenharia de Features (O Cérebro)
    returns = portfolio_brl.pct_change().dropna()
    
    # A: Volatilidade EWMA (Mais sensível)
    current_vol = vol_engine.calculate_ewma_volatility(returns).iloc[-1]
    
    # B: Drawdown & Velocidade
    pdi_calc = PDICalculator()
    dd_series = pdi_calc.calculate_drawdown_series(portfolio_brl)
    current_dd = dd_series.iloc[-1]
    
    # Velocidade da queda (Diferença do DD hoje vs ontem)
    dd_velocity = current_dd - dd_series.iloc[-2]

    # 4. Inferência da IA
    # Se fosse o primeiro uso, poderíamos treinar com dados históricos aqui
    # ml_brain.train_incremental(...) 
    
    risk_action = ml_brain.predict_risk_action(current_vol, current_dd, dd_velocity)
    risk_map = {0: "Manter", 1: "Reduzir Leve", 2: "Reduzir Forte", 3: "Liquidar/Cash"}
    ai_msg = risk_map.get(risk_action, "Incertoe")

    # 5. Cálculo do PDI Soberano
    pdi_metrics = pdi_calc.calculate(portfolio_brl)
    pdi_final = pdi_metrics['PDI']

    # 6. Decisão e Alertas
    print(f"DEBUG: Volatilidade EWMA: {current_vol:.2%}")
    print(f"DEBUG: Drawdown Atual: {current_dd:.2%}")
    
    status = monitor.check_risk(pdi_final, settings.HARD_LIMIT_DD, settings.ALERT_THRESHOLD)
    
    if risk_action > 0:
        monitor.notify(f"IA SUGERE AÇÃO DEFENSIVA: {ai_msg}", "WARNING")

    # 7. Persistência (Salvar tudo)
    db.log_metric(
        pdi=pdi_final,
        dd=current_dd,
        vol=current_vol,
        val_brl=portfolio_brl.iloc[-1],
        suggestion=ai_msg
    )
    
    if status != "OK":
        db.log_alert(status, f"PDI em {pdi_final:.2%} violou limites.")

    print("--- CICLO CONCLUÍDO E SALVO NO DB ---")

if __name__ == "__main__":
    run_system()