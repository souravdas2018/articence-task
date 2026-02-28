import logging
import os


def setup_logger(logger_name: str, log_file: str, level: int = logging.INFO) -> logging.Logger:
    """
    Set up and return a named logger that writes to logs/<log_file>.log.

    Args:
        logger_name: Unique name for the logger instance.
        log_file:    Base name of the log file (without extension).
        level:       Logging level (default: INFO).

    Returns:
        Configured Logger instance.
    """
    logger = logging.getLogger(logger_name)
    logger.setLevel(level)

    # Ensure the logs directory exists
    logs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'logs')
    os.makedirs(logs_dir, exist_ok=True)

    log_file_path = os.path.join(logs_dir, f'{log_file}.log')

    file_handler = logging.FileHandler(log_file_path)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)

    if not logger.hasHandlers():
        logger.addHandler(file_handler)

    return logger
