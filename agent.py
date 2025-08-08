from mesa import Agent

class Worker(Agent):
    def __init__(self, unique_id, model):
        super().__init__(unique_id, model)
        self.load = 0  # how much resource carried

    def step(self):
        x, y = self.pos

        # If there’s a ping in the model, bias movement toward it
        target = self.model.blackboard.get("hotspot")
        if target and self.random.random() < 0.7:
            tx, ty = target
            dx = 1 if tx > x else -1 if tx < x else 0
            dy = 1 if ty > y else -1 if ty < y else 0
            nx, ny = (x + dx) % self.model.grid.width, (y + dy) % self.model.grid.height
        else:
            # otherwise move randomly
            nx = (x + self.random.choice([-1, 0, 1])) % self.model.grid.width
            ny = (y + self.random.choice([-1, 0, 1])) % self.model.grid.height

        self.model.grid.move_agent(self, (nx, ny))

        # Collect resource from the cell
        val = self.model.resources[nx][ny]
        if val > 0:
            take = min(val, 1)  # unit harvest
            self.load += take
            self.model.resources[nx][ny] -= take

            # Drop/update a hotspot ping if this cell is still rich
            if self.model.resources[nx][ny] >= 2:
                self.model.blackboard["hotspot"] = (nx, ny)

        # Occasionally deposit at base (0,0) to create a simple loop
        if (nx, ny) == (0, 0) and self.load > 0:
            self.model.depot += self.load
            self.load = 0
