# Solución del ejercicio cap05_cambialo_lru.


class LruPolicy:
    name = "LRU"

    def __init__(self):
        self.last_used = {}

    def loaded(self, key, now):
        self.last_used[key] = now

    def used(self, key, now):
        self.last_used[key] = now

    def forget(self, key):
        self.last_used.pop(key, None)

    def choose_victim(self, candidates):
        known = [key for key in candidates if key in self.last_used]
        if not known:
            return None
        return min(known, key=lambda key: (self.last_used[key], key))
