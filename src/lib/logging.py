"""
Logging system for training metrics
"""
import logging
import os
from datetime import datetime
from typing import Optional


class TrainingLogger:
    """
    A logger specifically for training metrics and progress
    """
    
    def __init__(self, log_dir: str = "./logs", log_level: str = "INFO"):
        self.log_dir = log_dir
        self.log_level = getattr(logging, log_level.upper())
        
        # Create log directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        
        # Create a logger
        self.logger = logging.getLogger('training')
        self.logger.setLevel(self.log_level)
        
        # Create formatter
        self.formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Create file handler
        log_file = os.path.join(log_dir, f"training_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        self.file_handler = logging.FileHandler(log_file)
        self.file_handler.setLevel(self.log_level)
        self.file_handler.setFormatter(self.formatter)
        
        # Add handler to logger
        if not self.logger.handlers:
            self.logger.addHandler(self.file_handler)
    
    def log_epoch(self, epoch: int, total_epochs: int, train_loss: float, val_loss: float = None):
        """
        Log epoch metrics
        """
        progress = (epoch / total_epochs) * 100
        message = f"Epoch {epoch}/{total_epochs} - Progress: {progress:.1f}% - Train Loss: {train_loss:.4f}"
        if val_loss is not None:
            message += f" - Val Loss: {val_loss:.4f}"
        
        self.logger.info(message)
        
    def log_batch(self, epoch: int, batch: int, total_batches: int, loss: float):
        """
        Log batch metrics
        """
        self.logger.debug(f"Epoch {epoch}, Batch {batch}/{total_batches} - Loss: {loss:.4f}")
    
    def log_checkpoint(self, epoch: int, metric: float, is_best: bool = False):
        """
        Log model checkpoint info
        """
        status = " (Best)" if is_best else ""
        self.logger.info(f"Checkpoint saved at epoch {epoch}, metric: {metric:.4f}{status}")
    
    def log_early_stopping(self, epoch: int, reason: str = "No improvement"):
        """
        Log early stopping event
        """
        self.logger.info(f"Early stopping triggered at epoch {epoch}, reason: {reason}")
    
    def close(self):
        """
        Close the logger and release resources
        """
        if self.file_handler:
            self.file_handler.close()
            self.logger.removeHandler(self.file_handler)


def get_training_logger(log_dir: str = "./logs", log_level: str = "INFO") -> TrainingLogger:
    """
    Factory function to get a training logger
    """
    return TrainingLogger(log_dir, log_level)


def configure_logging_system():
    """
    Configure the global logging system for the application
    """
    import logging
    
    # Create a global logger configuration
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("./logs/app.log"),
            logging.StreamHandler()  # Also log to console
        ]
    )