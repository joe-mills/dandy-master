// API composable for interacting with the backend

export interface Campaign {
  id: string
  name: string
  description?: string
  system: string
  created_at: string
}

export interface Module {
  id: string
  campaign_id: string
  name: string
  description?: string
  file_path?: string
  parse_status: 'pending' | 'processing' | 'completed' | 'failed'
  location_count: number
  connection_count: number
  created_at: string
}

export interface Location {
  id: string
  name: string
  number?: string
  description: string
  features: string[]
  monsters: string[]
  treasure: string[]
  traps: string[]
  npcs: string[]
  read_aloud_text?: string
}

export interface GraphNode {
  id: string
  label: string
  number?: string
  description?: string
  has_monsters: boolean
  has_treasure: boolean
  has_traps: boolean
}

export interface GraphEdge {
  source: string
  target: string
  type: string
  is_locked: boolean
  is_hidden: boolean
}

export interface ModuleGraph {
  nodes: GraphNode[]
  edges: GraphEdge[]
}

export function useApi() {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase

  async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const response = await fetch(`${apiBase}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }))
      throw new Error(error.detail || `API error: ${response.status}`)
    }

    return response.json()
  }

  // Campaigns
  async function getCampaigns(): Promise<Campaign[]> {
    return fetchApi<Campaign[]>('/campaigns')
  }

  async function getCampaign(id: string): Promise<Campaign> {
    return fetchApi<Campaign>(`/campaigns/${id}`)
  }

  async function createCampaign(data: { name: string; description?: string; system?: string }): Promise<Campaign> {
    return fetchApi<Campaign>('/campaigns', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  // Modules
  async function getModule(id: string): Promise<Module> {
    return fetchApi<Module>(`/modules/${id}`)
  }

  async function createModule(campaignId: string, data: { name: string; description?: string }): Promise<Module> {
    return fetchApi<Module>(`/campaigns/${campaignId}/modules`, {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async function uploadModulePdf(moduleId: string, file: File): Promise<{ message: string; module_id: string; status: string }> {
    const formData = new FormData()
    formData.append('file', file)

    const response = await fetch(`${apiBase}/modules/${moduleId}/upload`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Upload failed' }))
      throw new Error(error.detail || 'Upload failed')
    }

    return response.json()
  }

  // Locations and Graph
  async function getModuleLocations(moduleId: string): Promise<Location[]> {
    return fetchApi<Location[]>(`/modules/${moduleId}/locations`)
  }

  async function getModuleGraph(moduleId: string): Promise<ModuleGraph> {
    return fetchApi<ModuleGraph>(`/modules/${moduleId}/graph`)
  }

  async function findPath(fromId: string, toId: string, avoidHidden = true): Promise<{ locations: any[]; connections: any[] }> {
    return fetchApi(`/locations/${fromId}/path/${toId}?avoid_hidden=${avoidHidden}`)
  }

  return {
    getCampaigns,
    getCampaign,
    createCampaign,
    getModule,
    createModule,
    uploadModulePdf,
    getModuleLocations,
    getModuleGraph,
    findPath,
  }
}
