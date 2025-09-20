import React, { ReactNode } from 'react'
import { usePermission } from '@/contexts/PermissionContext'
import { Result } from 'antd'

interface PermissionGuardProps {
  permission?: string
  permissions?: string[]
  requireAll?: boolean
  fallback?: ReactNode
  children: ReactNode
}

export const PermissionGuard: React.FC<PermissionGuardProps> = ({
  permission,
  permissions,
  requireAll = false,
  fallback,
  children,
}) => {
  const { hasPermission, hasAnyPermission, hasAllPermissions } = usePermission()

  const hasAccess = (() => {
    if (permission) {
      return hasPermission(permission)
    }
    if (permissions) {
      return requireAll ? hasAllPermissions(permissions) : hasAnyPermission(permissions)
    }
    return true
  })()

  if (!hasAccess) {
    return (
      <>
        {fallback || (
          <Result
            status="403"
            title="403"
            subTitle="Sorry, you are not authorized to access this page."
          />
        )}
      </>
    )
  }

  return <>{children}</>
}