from abc import ABC, abstractmethod

class LaporanGenerator(ABC):
    @abstractmethod
    def generate(self, data, path):
        """Menghasilkan laporan dari list object entity ke file path."""
        raise NotImplementedError
