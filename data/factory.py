class DataFactory:
    @staticmethod
    def get_provider(source_type: str) -> DataAdapter:
        if source_type == 'market':
            return YahooAdapter()
        elif source_type == 'macro':
            return MacroAdapter()
        else:
            raise ValueError("Fonte desconhecida")