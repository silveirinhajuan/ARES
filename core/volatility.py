import numpy as np
import pandas as pd

class VolatilityEngine:
    """
    Motor de volatilidade focado em reação rápida (RiskMetrics style).
    Usa EWMA (Média Móvel Exponencialmente Ponderada).
    """
    def __init__(self, lambda_factor=0.94):
        # Lambda 0.94 é o padrão da indústria (JP Morgan RiskMetrics) para dados diários
        self.lambda_factor = lambda_factor

    def calculate_ewma_volatility(self, returns: pd.Series) -> pd.Series:
        """
        Calcula a volatilidade EWMA recursiva.
        Fórmula: Var(t) = lambda * Var(t-1) + (1-lambda) * Retorno(t)^2
        """
        squared_returns = returns ** 2
        variance = squared_returns.ewm(alpha=(1 - self.lambda_factor), adjust=False).mean()
        volatility = np.sqrt(variance)
        # Anualizar (raiz de 252)
        return volatility * np.sqrt(252)

    def detect_regime(self, current_vol, historical_mean_vol):
        """
        Classifica o regime de mercado para alimentar a Rede Neural.
        0: Calmo / 1: Agitado / 2: Crise (Panic Mode)
        """
        ratio = current_vol / historical_mean_vol
        if ratio < 1.0: return 0  # Low Vol
        if ratio < 2.0: return 1  # High Vol
        return 2                  # Panic