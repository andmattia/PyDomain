import axios, { AxiosInstance } from 'axios'

class ApiService {
  private axiosInstance: AxiosInstance

  constructor() {
    this.axiosInstance = axios.create({
      baseURL: '/api',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor
    this.axiosInstance.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => {
        return Promise.reject(error)
      }
    )

    // Response interceptor
    this.axiosInstance.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('token')
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  get<T = any>(url: string, params?: any) {
    return this.axiosInstance.get<T>(url, { params })
  }

  post<T = any>(url: string, data?: any) {
    return this.axiosInstance.post<T>(url, data)
  }

  put<T = any>(url: string, data?: any) {
    return this.axiosInstance.put<T>(url, data)
  }

  delete<T = any>(url: string) {
    return this.axiosInstance.delete<T>(url)
  }
}

export const apiService = new ApiService()
export default apiService