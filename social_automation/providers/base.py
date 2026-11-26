import os
from pathlib import Path
from abc import ABC, abstractmethod

class BaseProvider(ABC):
    """Abstract base class for image generation providers."""

    @abstractmethod
    def generate(self, movie_id: int) -> dict:
        """Generate creatives for a movie.

        Should return a dict with keys 'instagram' and 'pinterest' containing
        paths to the generated images and any additional metadata.
        """
        raise NotImplementedError
