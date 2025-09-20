import apiService from './api'
import type { Book, CreateBookDto, UpdateBookDto, BookSearchParams } from '../types/book'
import type { PagedResult } from '../types/common'

class BookService {
  async searchBooks(params: BookSearchParams): Promise<PagedResult<Book>> {
    const response = await apiService.post<PagedResult<Book>>('/books/search', params)
    return response.data
  }

  async getBook(id: string): Promise<Book> {
    const response = await apiService.get<Book>(`/books/${id}`)
    return response.data
  }

  async getBookByIsbn(isbn: string): Promise<Book> {
    const response = await apiService.get<Book>(`/books/isbn/${isbn}`)
    return response.data
  }

  async createBook(data: CreateBookDto): Promise<Book> {
    const response = await apiService.post<Book>('/books', data)
    return response.data
  }

  async updateBook(id: string, data: UpdateBookDto): Promise<Book> {
    const response = await apiService.put<Book>(`/books/${id}`, data)
    return response.data
  }

  async deleteBook(id: string): Promise<void> {
    await apiService.delete(`/books/${id}`)
  }

  async getCategories(): Promise<string[]> {
    const response = await apiService.get<string[]>('/books/categories/list')
    return response.data
  }
}

export const bookService = new BookService()
export default bookService