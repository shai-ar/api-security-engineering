def authorize(tenant,subject,scopes,record,action):
    return bool(tenant and subject and action in {"read","write"} and action in scopes and record.get("tenant")==tenant and record.get("owner")==subject)
class Bucket:
    def __init__(self,capacity,rate,clock):
        if capacity<1 or rate<=0: raise ValueError("invalid limits")
        self.capacity=capacity; self.rate=rate; self.clock=clock
        self.tokens=capacity; self.last=clock()
    def allow(self):
        now=max(self.last,self.clock())
        self.tokens=min(self.capacity,self.tokens+(now-self.last)*self.rate)
        self.last=now
        if self.tokens<1: return False
        self.tokens-=1
        return True
