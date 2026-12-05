"""Configuração central de logs da API."""
import logging


def setup_logging(level: str) -> None:
    """Configura o logging global da API.
    
    Args: 
        level: Nível de log desejado (ex: 'INFO', 'DEBUG', 'ERROR')
    """
    logging.basicConfig(
        level=level,
        format='%(asctime)s %(levelname)-8s %(name)s: %(message)s',
    )