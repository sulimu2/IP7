"""
Early stopping mechanism implementation
"""
from typing import Optional
import torch


class EarlyStopping:
    """
    Early stopping to stop the training when the loss doesn't improve after
    a certain number of epochs.
    """
    
    def __init__(self, patience: int = 7, min_delta: float = 0.001, 
                 checkpoint_path: str = "best_model.pth"):
        """
        Args:
            patience: How many epochs to wait after the last time the monitored metric improved
            min_delta: Minimum change in the monitored metric to qualify as an improvement
            checkpoint_path: Path to save the best model
        """
        self.patience = patience
        self.min_delta = min_delta
        self.checkpoint_path = checkpoint_path
        
        self.counter = 0
        self.best_score: Optional[float] = None
        self.early_stop = False
        self.val_loss_min = float('inf')

    def __call__(self, val_loss: float, model: torch.nn.Module) -> bool:
        """
        Args:
            val_loss: Current validation loss
            model: Current model to save if it's the best
        Returns:
            True if training should stop, False otherwise
        """
        score = -val_loss

        if self.best_score is None:
            self.best_score = score
            self.save_checkpoint(val_loss, model)
        elif score < self.best_score + self.min_delta:
            self.counter += 1
            print(f'EarlyStopping counter: {self.counter} out of {self.patience}')
            if self.counter >= self.patience:
                self.early_stop = True
        else:
            self.best_score = score
            self.save_checkpoint(val_loss, model)
            self.counter = 0
        
        return self.early_stop

    def save_checkpoint(self, val_loss: float, model: torch.nn.Module):
        """
        Save model when validation loss decreases
        """
        if val_loss < self.val_loss_min:
            print(f'Validation loss decreased ({self.val_loss_min:.6f} --> {val_loss:.6f}). Saving model ...')
            torch.save(model.state_dict(), self.checkpoint_path)
            self.val_loss_min = val_loss