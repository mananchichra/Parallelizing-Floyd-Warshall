from collections import defaultdict
from typing import TypeVar, Callable, Iterable, Dict, List, Any, Tuple

K = TypeVar('K')
V = TypeVar('V')
R = TypeVar('R')

class SimpleMapReduce:
    def __init__(self, mapper: Callable[[K, V], Iterable[Tuple[K, V]]], 
                 reducer: Callable[[K, Iterable[V]], Iterable[Tuple[K, R]]]):
        self.mapper = mapper
        self.reducer = reducer
        
    def __call__(self, inputs: Iterable[Tuple[K, V]]) -> Dict[K, List[R]]:
        # Map phase
        mapped_values = []
        for key, value in inputs:
            mapped_values.extend(self.mapper(key, value))
            
        # Shuffle phase (group by key)
        shuffled = defaultdict(list)
        for key, value in mapped_values:
            shuffled[key].append(value)
            
        # Reduce phase
        reduced = {}
        for key, values in shuffled.items():
            reduced[key] = [v for _, v in self.reducer(key, values)]
            
        return reduced
    
    @staticmethod
    def identity_mapper(key: K, value: V) -> Iterable[Tuple[K, V]]:
        """A simple mapper that just passes through the key-value pairs"""
        yield (key, value)