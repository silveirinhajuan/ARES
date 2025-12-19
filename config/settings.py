import threading

class GlobalConfig:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(GlobalConfig, cls).__new__(cls)
                cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        # Parâmetros Soberanos
        self.HARD_LIMIT_DD = 0.20  # 20%
        self.ALERT_THRESHOLD = 0.18 # 18%
        self.BASE_CURRENCY = 'BRL'
        self.RISK_FREE_RATE_TICKER = '^TNX' # Exemplo
        self.INFLATION_TICKER_BR = 'IPCA'    # Placeholder para API BCB
        
        # Pesos Iniciais do PDI (Serão ajustados pela ML)
        self.WEIGHTS = {
            'max_hist': 0.2,
            'rolling_12m': 0.4,
            'rolling_6m': 0.2,
            'rolling_3m': 0.1,
            'expected': 0.1
        }

settings = GlobalConfig()