export interface GeneroResumen {
  id: number
  codigo: string
  nombre: string
}

export interface CategoriaResumen {
  id: number
  nombre: string
  slug: string
}

export interface CategoriaFiltro extends CategoriaResumen {
  padre_id: number | null
}

export interface MarcaResumen {
  id: number
  nombre: string
  slug: string
}

export interface MaterialResumen {
  id: number
  nombre: string
}

export interface ColorResumen {
  id: number
  nombre: string
  codigo_hex: string
}

export interface TallaResumen {
  id: number
  codigo: string
  etiqueta: string
  orden: number
}

export interface CatalogProduct {
  id: number
  referencia: string
  nombre: string
  descripcion_corta: string
  precio: number | string
  iva_incluido: boolean
  orden_destacado: number | null
  foto_principal: string | null
  en_stock: boolean
  stock_total: number
  genero: GeneroResumen
  categoria: CategoriaResumen
  marca: MarcaResumen
  material: MaterialResumen
}

export type FeaturedProduct = CatalogProduct

export interface FeaturedProductsResponse {
  items: FeaturedProduct[]
  total: number
}

export interface QuickFiltersResponse {
  generos: GeneroResumen[]
  tallas: TallaResumen[]
  colores: ColorResumen[]
  marcas: MarcaResumen[]
  materiales: MaterialResumen[]
  categorias: CategoriaFiltro[]
  precio_maximo: number | string
}

export type CatalogSort = 'newest' | 'price_asc' | 'price_desc' | 'name_asc'
export type CatalogFacet = 'categoria' | 'marca' | 'talla' | 'color' | 'material'

export interface CatalogFilters extends Partial<Record<CatalogFacet, string[]>> {
  q?: string
  genero?: string
  min_price?: string
  max_price?: string
  sort?: CatalogSort
  page?: number
  limit?: number
  sugerir?: boolean
  facetas?: boolean
}

export interface ProductsResponse {
  items: CatalogProduct[]
  page: number
  limit: number
  total: number
  total_pages: number
  suggestion: { q: string; total: number } | null
  facet_counts: { categorias: Record<number, number>; marcas: Record<number, number> } | null
}
