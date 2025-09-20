import React from 'react'
import { Tabs, Card } from 'antd'
import type { TabsProps } from 'antd'

const CirculationPage: React.FC = () => {
  const items: TabsProps['items'] = [
    {
      key: 'checkout',
      label: 'Check Out',
      children: (
        <Card>
          <h3>Check Out Books</h3>
          <p>Scan or enter book ISBN and member ID to check out books.</p>
        </Card>
      ),
    },
    {
      key: 'return',
      label: 'Return',
      children: (
        <Card>
          <h3>Return Books</h3>
          <p>Process book returns and calculate fines if applicable.</p>
        </Card>
      ),
    },
    {
      key: 'loans',
      label: 'Active Loans',
      children: (
        <Card>
          <h3>Active Loans</h3>
          <p>View and manage all active loans.</p>
        </Card>
      ),
    },
    {
      key: 'reservations',
      label: 'Reservations',
      children: (
        <Card>
          <h3>Book Reservations</h3>
          <p>Manage book reservations and notifications.</p>
        </Card>
      ),
    },
  ]

  return (
    <div>
      <h1>Circulation Management</h1>
      <Tabs defaultActiveKey="checkout" items={items} />
    </div>
  )
}

export default CirculationPage