import React from 'react'
import { Row, Col, Card, Statistic, Table, Tag } from 'antd'
import {
  BookOutlined,
  TeamOutlined,
  SwapOutlined,
  ClockCircleOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined,
} from '@ant-design/icons'
import { Line, Bar } from 'recharts'

const DashboardPage: React.FC = () => {
  // Mock data for demo
  const weeklyData = [
    { date: 'Mon', loans: 12, returns: 8 },
    { date: 'Tue', loans: 15, returns: 10 },
    { date: 'Wed', loans: 18, returns: 12 },
    { date: 'Thu', loans: 22, returns: 15 },
    { date: 'Fri', loans: 25, returns: 18 },
    { date: 'Sat', loans: 20, returns: 16 },
    { date: 'Sun', loans: 10, returns: 8 },
  ]

  const recentLoans = [
    {
      key: '1',
      book: '1984',
      member: 'John Doe',
      dueDate: '2024-01-25',
      status: 'active',
    },
    {
      key: '2',
      book: 'To Kill a Mockingbird',
      member: 'Jane Smith',
      dueDate: '2024-01-23',
      status: 'overdue',
    },
    {
      key: '3',
      book: 'Harry Potter',
      member: 'Bob Wilson',
      dueDate: '2024-01-28',
      status: 'active',
    },
  ]

  const columns = [
    {
      title: 'Book',
      dataIndex: 'book',
      key: 'book',
    },
    {
      title: 'Member',
      dataIndex: 'member',
      key: 'member',
    },
    {
      title: 'Due Date',
      dataIndex: 'dueDate',
      key: 'dueDate',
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
  ]

  return (
    <div>
      <h1>Dashboard</h1>

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Total Books"
              value={1250}
              prefix={<BookOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Active Members"
              value={342}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Books on Loan"
              value={89}
              prefix={<SwapOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Overdue Books"
              value={7}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} lg={12}>
          <Card title="Today's Activity">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="Books Checked Out"
                  value={15}
                  prefix={<ArrowUpOutlined />}
                  valueStyle={{ color: '#3f8600' }}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="Books Returned"
                  value={11}
                  prefix={<ArrowDownOutlined />}
                  valueStyle={{ color: '#cf1322' }}
                />
              </Col>
            </Row>
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="Member Activity">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic title="New Members (This Month)" value={8} />
              </Col>
              <Col span={12}>
                <Statistic title="Active Borrowers" value={45} />
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={16}>
          <Card title="Recent Loans">
            <Table
              columns={columns}
              dataSource={recentLoans}
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="Popular Categories">
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Fiction</span>
                <strong>45%</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Non-Fiction</span>
                <strong>25%</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Technology</span>
                <strong>15%</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>History</span>
                <strong>10%</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Science</span>
                <strong>5%</strong>
              </div>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default DashboardPage