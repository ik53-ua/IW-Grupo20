import http from '@/services/http'
import type { FeaturedProductsResponse, QuickFiltersResponse } from '@/types/catalog'

export async function fetchFeaturedProducts(limit = 12): Promise<FeaturedProductsResponse> {
  const { data } = await http.get<FeaturedProductsResponse>('/catalogo/destacados', {
    params: { limit },
    silentError: true,
  })
  return data
}

export async function fetchQuickFilters(): Promise<QuickFiltersResponse> {
  const { data } = await http.get<QuickFiltersResponse>('/catalogo/filtros', {
    skipGlobalLoading: true,
    silentError: true,
  })
  return data
}
