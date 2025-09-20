import React from 'react'
import { BrowserRouter } from 'react-router-dom'
import { Provider } from 'react-redux'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ConfigProvider } from 'antd'
import { store } from '@store/index'
import { AppRouter } from './router'
import { AuthProvider } from '@/contexts/AuthContext'
import { PermissionProvider } from '@/contexts/PermissionContext'
import { LocalizationProvider } from '@/contexts/LocalizationContext'
import './App.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
})

function App() {
  return (
    <Provider store={store}>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <ConfigProvider>
            <LocalizationProvider>
              <AuthProvider>
                <PermissionProvider>
                  <AppRouter />
                </PermissionProvider>
              </AuthProvider>
            </LocalizationProvider>
          </ConfigProvider>
        </BrowserRouter>
      </QueryClientProvider>
    </Provider>
  )
}

export default App