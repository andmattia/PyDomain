import React from 'react'
import { Card, Table, Button, Space, Tag } from 'antd'
import { PlusOutlined } from '@ant-design/icons'

const MembersPage: React.FC = () => {
  const columns = [
    {
      title: 'Member ID',
      dataIndex: 'membershipNumber',
      key: 'membershipNumber',
    },
    {
      title: 'Name',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: 'Email',
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={status === 'active' ? 'green' : 'red'}>
          {status.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Books Borrowed',
      dataIndex: 'booksBorrowed',
      key: 'booksBorrowed',
    },
    {
      title: 'Actions',
      key: 'actions',
      render: () => (
        <Space>
          <Button size="small">View</Button>
          <Button size="small">Edit</Button>
        </Space>
      ),
    },
  ]

  const data = [
    {
      key: '1',
      membershipNumber: 'MEM202401001',
      name: 'John Doe',
      email: 'john.doe@example.com',
      status: 'active',
      booksBorrowed: 2,
    },
    {
      key: '2',
      membershipNumber: 'MEM202401002',
      name: 'Jane Smith',
      email: 'jane.smith@example.com',
      status: 'active',
      booksBorrowed: 1,
    },
  ]

  return (
    <div>
      <h1>Members Management</h1>
      <Card>
        <div style={{ marginBottom: 16 }}>
          <Button type="primary" icon={<PlusOutlined />}>
            Add New Member
          </Button>
        </div>
        <Table columns={columns} dataSource={data} />
      </Card>
    </div>
  )
}

export default MembersPage