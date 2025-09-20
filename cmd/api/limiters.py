from dataclasses import dataclass

from token_bucket import Limiter, MemoryStorage


@dataclass(frozen=True)
class BucketState:
    addr: str
    capacity: int
    timestamp: float


class TrackingMemoryStorage(MemoryStorage):

    def bucket_states(self):
        """Yield BucketState objects for each address."""
        for addr, bucket in self._buckets.items():
            yield BucketState(
                addr=addr,
                capacity=bucket[0],
                timestamp=bucket[1],
            )

    def remove_bucket(self, addr: str):
        """Remove a bucket using its address key."""
        del self._buckets[addr]


class TrackingLimiter(Limiter):
    _storage: TrackingMemoryStorage

    def __init__(self, rate, capacity):
        super().__init__(rate, capacity, TrackingMemoryStorage())

    def clients(self):
        """Yield clients stored as BucketState objects from the storage."""
        yield from self._storage.bucket_states()

    def remove_client(self, addr: str):
        """Remove a client's data bucket from storage using client address."""
        self._storage.remove_bucket(addr)
