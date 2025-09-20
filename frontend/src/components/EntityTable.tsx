import React, { useState, useEffect, useCallback } from 'react'
import { Table, Button, Space, Popconfirm, message, TableProps } from 'antd'
import { EditOutlined, DeleteOutlined, PlusOutlined } from '@ant-design/icons'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useLocalization } from '@/contexts/LocalizationContext'
import { PermissionGuard } from './PermissionGuard'

export interface EntityTableColumn<T> {
  title: string
  dataIndex: string
  key: string
  render?: (value: any, record: T) => React.ReactNode
  sorter?: boolean
  filter?: boolean
}

interface EntityTableProps<T extends { id: string | number }> {
  entityName: string
  columns: EntityTableColumn<T>[]
  queryKey: string[]
  fetchFn: (params: any) => Promise<{ items: T[]; totalCount: number }>
  deleteFn?: (id: string | number) => Promise<void>
  createPermission?: string
  updatePermission?: string
  deletePermission?: string
  onEdit?: (record: T) => void
  onCreate?: () => void
  showActions?: boolean
}

export function EntityTable<T extends { id: string | number }>({
  entityName,
  columns,
  queryKey,
  fetchFn,
  deleteFn,
  createPermission,
  updatePermission,
  deletePermission,
  onEdit,
  onCreate,
  showActions = true,
}: EntityTableProps<T>) {
  const { t } = useLocalization()
  const queryClient = useQueryClient()
  const [pagination, setPagination] = useState({
    current: 1,
    pageSize: 10,
  })
  const [sorter, setSorter] = useState<any>({})
  const [filters, setFilters] = useState<any>({})

  const { data, isLoading } = useQuery({
    queryKey: [...queryKey, pagination, sorter, filters],
    queryFn: () =>
      fetchFn({
        skip: (pagination.current - 1) * pagination.pageSize,
        maxResultCount: pagination.pageSize,
        sorting: sorter.field ? `${sorter.field} ${sorter.order === 'ascend' ? 'ASC' : 'DESC'}` : undefined,
        ...filters,
      }),
  })

  const deleteMutation = useMutation({
    mutationFn: deleteFn!,
    onSuccess: () => {
      message.success(t('common.deleteSuccess'))
      queryClient.invalidateQueries({ queryKey })
    },
    onError: () => {
      message.error(t('common.deleteError'))
    },
  })

  const handleTableChange: TableProps<T>['onChange'] = (pagination, filters, sorter) => {
    setPagination({
      current: pagination.current || 1,
      pageSize: pagination.pageSize || 10,
    })
    setFilters(filters)
    setSorter(sorter)
  }

  const handleDelete = useCallback((id: string | number) => {
    deleteMutation.mutate(id)
  }, [deleteMutation])

  const actionColumn: EntityTableColumn<T> = {
    title: t('common.actions'),
    key: 'actions',
    dataIndex: 'actions',
    render: (_, record) => (
      <Space>
        {onEdit && updatePermission && (
          <PermissionGuard permission={updatePermission}>
            <Button
              type="link"
              icon={<EditOutlined />}
              onClick={() => onEdit(record)}
            >
              {t('common.edit')}
            </Button>
          </PermissionGuard>
        )}
        {deleteFn && deletePermission && (
          <PermissionGuard permission={deletePermission}>
            <Popconfirm
              title={t('common.deleteConfirm')}
              onConfirm={() => handleDelete(record.id)}
              okText={t('common.yes')}
              cancelText={t('common.no')}
            >
              <Button type="link" danger icon={<DeleteOutlined />}>
                {t('common.delete')}
              </Button>
            </Popconfirm>
          </PermissionGuard>
        )}
      </Space>
    ),
  }

  const tableColumns = showActions ? [...columns, actionColumn] : columns

  return (
    <div className="entity-table">
      {onCreate && createPermission && (
        <PermissionGuard permission={createPermission}>
          <div style={{ marginBottom: 16 }}>
            <Button type="primary" icon={<PlusOutlined />} onClick={onCreate}>
              {t('common.create')} {entityName}
            </Button>
          </div>
        </PermissionGuard>
      )}

      <Table<T>
        columns={tableColumns}
        dataSource={data?.items || []}
        rowKey="id"
        loading={isLoading}
        onChange={handleTableChange}
        pagination={{
          current: pagination.current,
          pageSize: pagination.pageSize,
          total: data?.totalCount || 0,
          showSizeChanger: true,
          showTotal: (total) => `${t('common.total')} ${total} ${t('common.items')}`,
        }}
      />
    </div>
  )
}