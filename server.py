# Try the newer paths first, then fall back to older ones.
try:
    from mesa.visualization import ModularServer
except Exception:
    try:
        from mesa.visualization.ModularServer import ModularServer
    except Exception:
        from mesa.visualization.ModularVisualization import ModularServer  # very old Mesa

try:
    from mesa.visualization.modules import CanvasGrid, ChartModule
except Exception:
    # ultra-old fallback names if needed
    from mesa.visualization.modules import CanvasGrid, ChartModule  # likely still correct


from model import ForageModel

def agent_portrayal(agent):
    # visible red agents with thin black outline
    return {
        "Shape": "circle",
        "r": 0.7,
        "Layer": 1,
        "Filled": "true",
        "Color": "#e74c3c",
        "stroke": "#222",
        "stroke_width": 1,
    }

def resource_portrayal(model):
    # background heatmap via per-cell portrayal (list, so we can add agents on top)
    tiles = []
    w, h = model.grid.width, model.grid.height
    maxv = max(1, max(max(col) for col in model.resources))
    for x in range(w):
        for y in range(h):
            v = model.resources[x][y] / maxv
            # higher resource -> darker tile (increase contrast: 85%..35%)
            light = 85 - int(50 * v)
            tiles.append({
                "Shape": "rect",
                "w": 1,
                "h": 1,
                "Filled": "true",
                "Color": f"hsl(210, 50%, {light}%)",
                "Layer": 0,
                "x": x,
                "y": y,
            })
    return tiles

class ResourceCanvas(CanvasGrid):
    def render(self, model):
        from collections import defaultdict
        layers = defaultdict(list)
        # background tiles on layer 0
        tiles = list(resource_portrayal(model))
        for t in tiles:
            t["Layer"] = 0
            layers[0].append(t)
        # add agents as separate shapes layered above (layer 1)
        for cell in model.grid.coord_iter():
            # Support both (contents, x, y) and (contents, (x, y)) tuple shapes
            try:
                contents, x, y = cell
            except ValueError:
                contents, (x, y) = cell
            if not contents:
                continue
            for a in contents:
                ap = agent_portrayal(a)
                ap.update({"x": x, "y": y, "Layer": 1})
                layers[1].append(ap)
        return layers

canvas = ResourceCanvas(agent_portrayal, 20, 20, 500, 500)

# Temporarily run without chart to ensure grid renders correctly in the browser.
server = ModularServer(ForageModel, [canvas], "Forage MAS",
                       {"width": 20, "height": 20, "N": 12})
server.port = 8521
