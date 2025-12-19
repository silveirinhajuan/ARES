from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, JSON
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

# --- Definição das Tabelas ---

class DailyMetric(Base):
    __tablename__ = 'daily_metrics'
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.utcnow)
    pdi_value = Column(Float)            # Valor do PDI calculado
    drawdown_current = Column(Float)     # DD atual
    volatility_ewma = Column(Float)      # Volatilidade usada
    portfolio_value_brl = Column(Float)  # Valor total em BRL
    ml_suggestion = Column(String)       # O que a IA sugeriu
    
class AlertLog(Base):
    __tablename__ = 'alerts'
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.utcnow)
    level = Column(String)  # INFO, WARNING, CRITICAL
    message = Column(String)
    acknowledged = Column(Integer, default=0) # 0=Não, 1=Sim (Humano viu)

# --- Gerenciador de DB ---

class DatabaseManager:
    def __init__(self, connection_string="sqlite:///portfolio.db"):
        self.engine = create_engine(connection_string)
        Base.metadata.create_all(self.engine) # Cria tabelas se não existirem
        self.Session = sessionmaker(bind=self.engine)

    def log_metric(self, pdi, dd, vol, val_brl, suggestion):
        session = self.Session()
        metric = DailyMetric(
            pdi_value=pdi,
            drawdown_current=dd,
            volatility_ewma=vol,
            portfolio_value_brl=val_brl,
            ml_suggestion=str(suggestion)
        )
        session.add(metric)
        session.commit()
        session.close()

    def log_alert(self, level, message):
        session = self.Session()
        alert = AlertLog(level=level, message=message)
        session.add(alert)
        session.commit()
        session.close()
        
    def get_history(self):
        # Retorna DataFrame para o Dashboard
        import pandas as pd
        return pd.read_sql(self.Session().query(DailyMetric).statement, self.Session().bind)