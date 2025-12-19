import numpy as np
import pandas as pd
from abc import ABC, abstractmethod
from config.settings import settings

class RiskStrategy(ABC):
    @abstractmethod
    def calculate(self, series: pd.Series):
        pass

class PDICalculator(RiskStrategy):
    """Calculadora do Personal Drawdown Index"""
    def __init__(self, ml_adjusted_weights=None):
        self.weights = ml_adjusted_weights if ml_adjusted_weights else settings.WEIGHTS

    def calculate_drawdown_series(self, series: pd.Series) -> pd.Series:
        peak = series.cummax()
        dd = (series - peak) / peak
        return dd.abs() # Trabalhamos com DD positivo para cálculos de risco

    def calculate(self, series: pd.Series) -> dict:
        dd_series = self.calculate_drawdown_series(series)
        
        # Métricas Componentes
        max_hist_dd = dd_series.max()
        current_dd = dd_series.iloc[-1]
        
        # Rolling DDs (Média dos piores DDs nas janelas)
        roll_12m = dd_series.rolling(window=252).max().iloc[-1]
        roll_6m = dd_series.rolling(window=126).max().iloc[-1]
        roll_3m = dd_series.rolling(window=63).max().iloc[-1]
        
        # Expected DD (Simplificado: VaR Histórico 95% convertido em DD provável)
        expected_dd = np.percentile(dd_series, 95)

        # Cálculo Ponderado do PDI
        pdi_score = (
            self.weights['max_hist'] * max_hist_dd +
            self.weights['rolling_12m'] * roll_12m +
            self.weights['rolling_6m'] * roll_6m +
            self.weights['rolling_3m'] * roll_3m +
            self.weights['expected'] * expected_dd
        )
        
        return {
            "PDI": pdi_score,
            "components": {
                "max_hist": max_hist_dd,
                "roll_12m": roll_12m,
                "current": current_dd
            }
        }