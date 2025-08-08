from mesa import Model
from mesa.space import MultiGrid
from mesa.time import RandomActivation
from mesa.datacollection import DataCollector
from agent import Worker

def total_resource(model):
    return sum(sum(col) for col in model.resources)

def depot_stock(model):
    return model.depot

class ForageModel(Model):
    def __init__(self, width=20, height=20, N=10, seed=None):
        super().__init__(seed=seed)
        self.grid = MultiGrid(width, height, torus=True)
        self.schedule = RandomActivation(self)
        self.depot = 0
        self.blackboard = {}  # simple shared memory

        # Seed resource field (a few rich patches)
        self.resources = [[0 for _ in range(height)] for _ in range(width)]
        for _ in range(4):
            cx, cy = self.random.randrange(width), self.random.randrange(height)
            for i in range(-2, 3):
                for j in range(-2, 3):
                    x, y = (cx + i) % width, (cy + j) % height
                    self.resources[x][y] += max(0, 4 - abs(i) - abs(j))

        # Create agents
        for i in range(N):
            a = Worker(i, self)
            self.schedule.add(a)
            x, y = self.random.randrange(width), self.random.randrange(height)
            self.grid.place_agent(a, (x, y))

        self.datacollector = DataCollector(
            model_reporters={
                "TotalResourceLeft": total_resource,
                "Depot": depot_stock
            }
        )

    def step(self):
        self.datacollector.collect(self)
        self.schedule.step()
