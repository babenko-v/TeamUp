from dataclasses import dataclass

@dataclass
class QdrantSettings:
    host: str
    port: int