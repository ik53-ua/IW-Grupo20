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

export interface FeaturedProduct {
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
}
