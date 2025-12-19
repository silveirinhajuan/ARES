from abc import ABC, abstractmethod
import yfinance as yf
import pandas as pd

class DataAdapter(ABC):
    @abstractmethod
    def fetch_history(self, ticker: str, start_date: str) -> pd.DataFrame:
        pass

class YahooAdapter(DataAdapter):
    def fetch_history(self, ticker: str, start_date: str = "2020-01-01") -> pd.DataFrame:
        # Normalização de dados (Adapter)
        data = yf.download(ticker, start=start_date, progress=False)
        if len(data) < 252: # Regra de Negócio: Penalização < 1 ano
            print(f"ALERTA: Ativo {ticker} tem histórico curto (< 1 ano). Risco elevado.")
        
        # Flatten MultiIndex se necessário
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)
            
        return data['Close']

class MacroAdapter(DataAdapter):
    """Placeholder para API do Banco Central / FRED"""
    def fetch_history(self, ticker: str, start_date: str) -> pd.DataFrame:
        # Simulação de dados macro
        return pd.Series(0.005, index=pd.date_range(start=start_date, periods=100))+