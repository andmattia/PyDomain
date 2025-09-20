export interface PagedResult<T> {
  items: T[]
  totalCount: number
  skip: number
  maxResultCount: number
}

export interface PagedRequest {
  skip: number
  maxResultCount: number
  sorting?: string
}