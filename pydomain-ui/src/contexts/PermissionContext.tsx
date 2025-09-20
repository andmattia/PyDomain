import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { useAuth } from './AuthContext'
import { permissionService } from '@services/permission.service'

interface PermissionContextType {
  permissions: string[]
  hasPermission: (permission: string) => boolean
  hasAnyPermission: (permissions: string[]) => boolean
  hasAllPermissions: (permissions: string[]) => boolean
  refreshPermissions: () => Promise<void>
}

const PermissionContext = createContext<PermissionContextType | undefined>(undefined)

export const usePermission = () => {
  const context = useContext(PermissionContext)
  if (!context) {
    throw new Error('usePermission must be used within a PermissionProvider')
  }
  return context
}

interface PermissionProviderProps {
  children: ReactNode
}

export const PermissionProvider: React.FC<PermissionProviderProps> = ({ children }) => {
  const { user } = useAuth()
  const [permissions, setPermissions] = useState<string[]>([])

  useEffect(() => {
    if (user) {
      loadPermissions()
    } else {
      setPermissions([])
    }
  }, [user])

  const loadPermissions = async () => {
    try {
      const userPermissions = await permissionService.getUserPermissions()
      setPermissions(userPermissions)
    } catch (error) {
      console.error('Failed to load permissions:', error)
      setPermissions([])
    }
  }

  const hasPermission = (permission: string): boolean => {
    return permissions.includes(permission)
  }

  const hasAnyPermission = (requiredPermissions: string[]): boolean => {
    return requiredPermissions.some(permission => hasPermission(permission))
  }

  const hasAllPermissions = (requiredPermissions: string[]): boolean => {
    return requiredPermissions.every(permission => hasPermission(permission))
  }

  const refreshPermissions = async () => {
    await loadPermissions()
  }

  const value: PermissionContextType = {
    permissions,
    hasPermission,
    hasAnyPermission,
    hasAllPermissions,
    refreshPermissions,
  }

  return <PermissionContext.Provider value={value}>{children}</PermissionContext.Provider>
}