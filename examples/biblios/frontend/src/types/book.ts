export enum BookStatus {
  AVAILABLE = 'available',
  CHECKED_OUT = 'checked_out',
  RESERVED = 'reserved',
  LOST = 'lost',
  DAMAGED = 'damaged',
  IN_REPAIR = 'in_repair',
}

export interface Book {
  id: string
  isbn: string
  title: string
  author: string
  publisher: string
  publicationYear: number
  category: string
  status: BookStatus
  totalCopies: number
  availableCopies: number
  location?: string
  description?: string
  coverImageUrl?: string
  language: string
  pages?: number
  edition?: string
  creationTime?: string
  creatorId?: string
  lastModificationTime?: string
  lastModifierId?: string
}

export interface CreateBookDto {
  isbn: string
  title: string
  author: string
  publisher: string
  publicationYear: number
  category: string
  totalCopies?: number
  location?: string
  description?: string
  coverImageUrl?: string
  language?: string
  pages?: number
  edition?: string
}

export interface UpdateBookDto {
  title?: string
  author?: string
  publisher?: string
  publicationYear?: number
  category?: string
  totalCopies?: number
  location?: string
  description?: string
  coverImageUrl?: string
  language?: string
  pages?: number
  edition?: string
}

export interface BookSearchParams {
  title?: string
  author?: string
  isbn?: string
  category?: string
  status?: BookStatus
  skip: number
  maxResultCount: number
  sorting?: string
}