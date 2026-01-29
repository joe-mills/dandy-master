<template>
  <div class="relative w-full h-full">
    <svg ref="svgRef" class="w-full h-full" />

    <!-- Legend -->
    <div class="absolute top-4 left-4 bg-dungeon/90 border border-gold/30 rounded-lg p-3 text-sm">
      <div class="font-semibold text-gold mb-2">Legend</div>
      <div class="space-y-1">
        <div class="flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-gold" />
          <span class="text-gray-300">Location</span>
        </div>
        <div class="flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-red-500" />
          <span class="text-gray-300">Has Monsters</span>
        </div>
        <div class="flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-yellow-500" />
          <span class="text-gray-300">Has Treasure</span>
        </div>
        <div class="flex items-center gap-2">
          <span class="w-3 h-3 rounded-full bg-purple-500" />
          <span class="text-gray-300">Has Traps</span>
        </div>
      </div>
    </div>

    <!-- Controls -->
    <div class="absolute top-4 right-4 flex gap-2">
      <button
        class="bg-dungeon/90 border border-gold/30 rounded-lg px-3 py-2 text-gold hover:bg-gold/20"
        @click="zoomIn"
      >
        +
      </button>
      <button
        class="bg-dungeon/90 border border-gold/30 rounded-lg px-3 py-2 text-gold hover:bg-gold/20"
        @click="zoomOut"
      >
        -
      </button>
      <button
        class="bg-dungeon/90 border border-gold/30 rounded-lg px-3 py-2 text-gold hover:bg-gold/20"
        @click="resetZoom"
      >
        Reset
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import * as d3 from 'd3'
import type { GraphNode, GraphEdge } from '~/composables/useApi'

const props = defineProps<{
  nodes: GraphNode[]
  edges: GraphEdge[]
}>()

const emit = defineEmits<{
  (e: 'nodeClick', node: GraphNode): void
}>()

const svgRef = ref<SVGSVGElement>()

let simulation: d3.Simulation<any, any> | null = null
let zoom: d3.ZoomBehavior<SVGSVGElement, unknown> | null = null
let svg: d3.Selection<SVGSVGElement, unknown, null, undefined> | null = null
let g: d3.Selection<SVGGElement, unknown, null, undefined> | null = null

function getNodeColor(node: GraphNode): string {
  if (node.has_traps) return '#a855f7' // purple
  if (node.has_monsters) return '#ef4444' // red
  if (node.has_treasure) return '#eab308' // yellow
  return '#d4a84b' // gold
}

function getEdgeStyle(edge: GraphEdge): { stroke: string; dasharray: string } {
  if (edge.is_hidden) {
    return { stroke: '#6b7280', dasharray: '5,5' }
  }
  if (edge.is_locked) {
    return { stroke: '#ef4444', dasharray: '2,2' }
  }
  return { stroke: '#4a4a4a', dasharray: 'none' }
}

function initGraph() {
  if (!svgRef.value || props.nodes.length === 0) return

  // Clear previous
  d3.select(svgRef.value).selectAll('*').remove()

  const width = svgRef.value.clientWidth
  const height = svgRef.value.clientHeight

  svg = d3.select(svgRef.value)

  // Create zoom behavior
  zoom = d3.zoom<SVGSVGElement, unknown>()
    .scaleExtent([0.1, 4])
    .on('zoom', (event) => {
      g?.attr('transform', event.transform)
    })

  svg.call(zoom)

  // Create container group for zoom/pan
  g = svg.append('g')

  // Create a map for quick node lookup
  const nodeMap = new Map(props.nodes.map(n => [n.id, n]))

  // Prepare links data
  const links = props.edges
    .filter(e => nodeMap.has(e.source) && nodeMap.has(e.target))
    .map(e => ({
      ...e,
      source: e.source,
      target: e.target,
    }))

  // Prepare nodes data
  const nodes = props.nodes.map(n => ({ ...n }))

  // Create simulation
  simulation = d3.forceSimulation(nodes as any)
    .force('link', d3.forceLink(links as any)
      .id((d: any) => d.id)
      .distance(100))
    .force('charge', d3.forceManyBody().strength(-300))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collision', d3.forceCollide().radius(40))

  // Draw edges
  const link = g.append('g')
    .selectAll('line')
    .data(links)
    .join('line')
    .attr('stroke', d => getEdgeStyle(d).stroke)
    .attr('stroke-dasharray', d => getEdgeStyle(d).dasharray)
    .attr('stroke-width', 2)

  // Draw edge labels
  const linkLabel = g.append('g')
    .selectAll('text')
    .data(links)
    .join('text')
    .attr('font-size', 10)
    .attr('fill', '#6b7280')
    .attr('text-anchor', 'middle')
    .text(d => d.type === 'door' ? '' : d.type)

  // Draw nodes
  const node = g.append('g')
    .selectAll('g')
    .data(nodes)
    .join('g')
    .attr('cursor', 'pointer')
    .call(d3.drag<any, any>()
      .on('start', dragstarted)
      .on('drag', dragged)
      .on('end', dragended))
    .on('click', (event, d) => {
      emit('nodeClick', d as GraphNode)
    })

  // Node circles
  node.append('circle')
    .attr('r', 20)
    .attr('fill', d => getNodeColor(d as GraphNode))
    .attr('stroke', '#1a1a2e')
    .attr('stroke-width', 2)

  // Node labels
  node.append('text')
    .attr('dy', 35)
    .attr('text-anchor', 'middle')
    .attr('fill', '#e5e5e5')
    .attr('font-size', 12)
    .attr('font-weight', 'bold')
    .text(d => d.number || d.label.substring(0, 15))

  // Node number inside circle
  node.append('text')
    .attr('dy', 5)
    .attr('text-anchor', 'middle')
    .attr('fill', '#1a1a2e')
    .attr('font-size', 12)
    .attr('font-weight', 'bold')
    .text(d => d.number || '')

  // Update positions on tick
  simulation.on('tick', () => {
    link
      .attr('x1', (d: any) => d.source.x)
      .attr('y1', (d: any) => d.source.y)
      .attr('x2', (d: any) => d.target.x)
      .attr('y2', (d: any) => d.target.y)

    linkLabel
      .attr('x', (d: any) => (d.source.x + d.target.x) / 2)
      .attr('y', (d: any) => (d.source.y + d.target.y) / 2)

    node.attr('transform', (d: any) => `translate(${d.x},${d.y})`)
  })

  function dragstarted(event: any) {
    if (!event.active) simulation?.alphaTarget(0.3).restart()
    event.subject.fx = event.subject.x
    event.subject.fy = event.subject.y
  }

  function dragged(event: any) {
    event.subject.fx = event.x
    event.subject.fy = event.y
  }

  function dragended(event: any) {
    if (!event.active) simulation?.alphaTarget(0)
    event.subject.fx = null
    event.subject.fy = null
  }
}

function zoomIn() {
  if (svg && zoom) {
    svg.transition().call(zoom.scaleBy, 1.3)
  }
}

function zoomOut() {
  if (svg && zoom) {
    svg.transition().call(zoom.scaleBy, 0.7)
  }
}

function resetZoom() {
  if (svg && zoom) {
    svg.transition().call(zoom.transform, d3.zoomIdentity)
  }
}

watch(() => [props.nodes, props.edges], () => {
  initGraph()
}, { deep: true })

onMounted(() => {
  initGraph()
})

onUnmounted(() => {
  simulation?.stop()
})
</script>
