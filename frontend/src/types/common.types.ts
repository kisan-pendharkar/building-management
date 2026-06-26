export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface ApiError {
  detail: string
  error_code: string
  status_code: number
}

export interface SelectOption {
  value: string | number
  label: string
}

export interface DateRange {
  start: string
  end: string
}

export interface QueryParams {
  page?: number
  page_size?: number
  search?: string
  ordering?: string
  [key: string]: string | number | boolean | undefined
}
