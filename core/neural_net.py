import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import os

class AdaptiveRiskML:
    def __init__(self):
        # Classificador: Devemos reduzir risco? 
        # 0 = Manter, 1 = Reduzir 25%, 2 = Reduzir 50%, 3 = Cash (Crise)
        self.model = MLPClassifier(
            hidden_layer_sizes=(16, 8), 
            activation='relu', 
            solver='adam', 
            max_iter=500,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.model_path = "data/ml_model.pkl"

    def train_incremental(self, features, labels):
        """
        Treino incremental (simulado) para recalibragem diária.
        Features: [Volatilidade EWMA, Drawdown Atual, Velocidade da Queda]
        """
        X_scaled = self.scaler.partial_fit(features).transform(features)
        
        classes = np.array([0, 1, 2, 3]) # Classes possíveis
        self.model.partial_fit(X_scaled, labels, classes=classes)
        self.is_fitted = True
        self.save_model()

    def predict_risk_action(self, ewma_vol, current_dd, dd_velocity):
        if not self.is_fitted:
            return 0 # Default: Manter
            
        features = np.array([[ewma_vol, current_dd, dd_velocity]])
        X_scaled = self.scaler.transform(features)
        action_code = self.model.predict(X_scaled)[0]
        return action_code

    def save_model(self):
        # Persistência simples do modelo
        with open(self.model_path, 'wb') as f:
            pickle.dump((self.model, self.scaler, self.is_fitted), f)

    def load_model(self):
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.model, self.scaler, self.is_fitted = pickle.load(f)