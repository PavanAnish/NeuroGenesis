import networkx as nx
import pygame

GREEN = (22, 199, 132)
RED = (239, 68, 68)
GREY = (75, 85, 99)
TEXT = (229, 231, 235)


def node_positions(genome, config, rect):
    inputs = config.genome_config.input_keys
    outputs = config.genome_config.output_keys
    graph = nx.DiGraph()
    graph.add_nodes_from(inputs + list(genome.nodes))
    graph.add_edges_from((a, b) for (a, b), c in genome.connections.items() if c.enabled)
    levels = {}
    for node in nx.topological_sort(graph):
        levels[node] = max((levels[p] + 1 for p in graph.predecessors(node)), default=0)
    last = max(levels.values(), default=1) or 1
    groups = {}
    for node in graph:
        if node in inputs:
            layer = 0
        elif node in outputs:
            layer = last + 1
        else:
            layer = levels[node]
        groups.setdefault(layer, []).append(node)
    positions = {}
    max_layer = max(groups, default=1) or 1
    for layer, nodes in groups.items():
        for i, node in enumerate(sorted(nodes)):
            positions[node] = (int(rect.left + 48 + (rect.width-96)*layer/max_layer),
                               int(rect.top + 30 + (rect.height-60)*(i+1)/(len(nodes)+1)))
    return positions


def draw(surface, genome, config, values, rect, font, weights=True, activations=True, phase=0):
    positions = node_positions(genome, config, rect)
    for (a, b), gene in genome.connections.items():
        if a not in positions or b not in positions:
            continue
        p, q = positions[a], positions[b]
        color = (GREEN if gene.weight >= 0 else RED) if gene.enabled else GREY
        pygame.draw.line(surface, color, p, q, min(6, 1 + int(abs(gene.weight))))
        dx, dy = q[0]-p[0], q[1]-p[1]
        length = max(1, (dx*dx+dy*dy)**0.5)
        ux, uy = dx/length, dy/length
        tip = (q[0]-ux*16, q[1]-uy*16)
        pygame.draw.polygon(surface, color, [tip, (tip[0]-ux*9-uy*4, tip[1]-uy*9+ux*4),
                                             (tip[0]-ux*9+uy*4, tip[1]-uy*9-ux*4)])
        if activations and gene.enabled and a in values:
            # Mark actual weighted contributions along the directed edge.
            strength = min(1, abs(values[a] * gene.weight))
            t = 0.15 + 0.65 * (phase % 1)
            pygame.draw.circle(surface, (220, 235, 255),
                               (int(p[0]+t*dx), int(p[1]+t*dy)), 2+int(3*strength))
        if weights:
            label = font.render(f'{gene.weight:.1f}', True, TEXT)
            surface.blit(label, ((p[0]+q[0])//2, (p[1]+q[1])//2))
    names = dict(zip(config.genome_config.input_keys, ['X', 'Y', 'Pad']))
    names.update(zip(config.genome_config.output_keys, ['Left', 'Right']))
    for node, p in positions.items():
        value = values.get(node)
        brightness = min(1, abs(value)) if value is not None and activations else 0.4
        color = (int(55+100*brightness), int(85+120*brightness), int(120+120*brightness))
        pygame.draw.circle(surface, color, p, 13)
        pygame.draw.circle(surface, TEXT, p, 13, 1)
        label = names.get(node, str(node))
        if activations and value is not None:
            label += f' {value:.2f}'
        surface.blit(font.render(label, True, TEXT), (p[0]-22, p[1]+16))
    return positions

def inspect(genome, config, values, rect, point):
    positions = node_positions(genome, config, rect)
    x, y = point
    for node, (nx_, ny_) in positions.items():
        if (x-nx_)**2 + (y-ny_)**2 < 16**2:
            value = values.get(node)
            return f'Node {node}  |  activation {value:.3f}' if value is not None else f'Node {node}  |  inactive'
    nearest = None
    distance = 8
    for (a, b), gene in genome.connections.items():
        if a not in positions or b not in positions:
            continue
        px, py = positions[a]
        qx, qy = positions[b]
        dx, dy = qx-px, qy-py
        t = max(0, min(1, ((x-px)*dx + (y-py)*dy) / max(1, dx*dx+dy*dy)))
        d = ((x-px-t*dx)**2 + (y-py-t*dy)**2)**0.5
        if d < distance:
            distance = d
            nearest = (a, b, gene)
    if nearest:
        a, b, gene = nearest
        return f'{a} → {b}  |  weight {gene.weight:.3f}  |  ' + ('enabled' if gene.enabled else 'disabled')
    return 'Hover over a node or connection to inspect it'
