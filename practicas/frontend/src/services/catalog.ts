import http from '@/services/http'
import type {
  CatalogFilters,
  FeaturedProductsResponse,
  ProductsResponse,
  QuickFiltersResponse,
} from '@/types/catalog'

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

export async function fetchProducts(
  filters: CatalogFilters,
  signal: AbortSignal,
): Promise<ProductsResponse> {
  const { data } = await http.get<ProductsResponse>('/products', {
    params: filters,
    paramsSerializer: { indexes: null },
    signal,
    skipGlobalLoading: true,
    silentError: true,
  })
  return data
}
