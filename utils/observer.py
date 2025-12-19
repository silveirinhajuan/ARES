class Subject:
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        self._observers.append(observer)

    def notify(self, message, level):
        for observer in self._observers:
            observer.update(message, level)

class ConsoleAlert:
    def update(self, message, level):
        prefix = "[VIOLAÇÃO]" if level == 'CRITICAL' else "[INFO]"
        print(f"{prefix} {message}")

class RiskMonitor(Subject):
    def check_risk(self, pdi_value, limit, alert_threshold):
        status = "OK"
        if pdi_value >= limit:
            self.notify(f"HARD LIMIT ATINGIDO: PDI {pdi_value:.2%}. PARE TUDO.", "CRITICAL")
            status = "CRITICAL"
        elif pdi_value >= alert_threshold:
            self.notify(f"VIOLAÇÃO IMINENTE: PDI {pdi_value:.2%}. Preparar hedge.", "WARNING")
            status = "WARNING"
        else:
            self.notify(f"Sistema Operante. PDI {pdi_value:.2%}", "INFO")
        return status