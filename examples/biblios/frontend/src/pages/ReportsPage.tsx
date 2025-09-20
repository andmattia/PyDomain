import React from 'react'
import { Card, DatePicker, Button, Space, Select } from 'antd'
import { DownloadOutlined } from '@ant-design/icons'

const { RangePicker } = DatePicker

const ReportsPage: React.FC = () => {
  return (
    <div>
      <h1>Reports</h1>

      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        <Card title="Generate Reports">
          <Space direction="vertical" size="middle" style={{ width: '100%' }}>
            <div>
              <label style={{ display: 'block', marginBottom: 8 }}>Report Type:</label>
              <Select style={{ width: 300 }} placeholder="Select report type">
                <Select.Option value="circulation">Circulation Report</Select.Option>
                <Select.Option value="inventory">Inventory Report</Select.Option>
                <Select.Option value="member">Member Activity Report</Select.Option>
                <Select.Option value="fines">Fines Report</Select.Option>
                <Select.Option value="popular">Popular Books Report</Select.Option>
              </Select>
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: 8 }}>Date Range:</label>
              <RangePicker />
            </div>

            <Button type="primary" icon={<DownloadOutlined />}>
              Generate Report
            </Button>
          </Space>
        </Card>

        <Card title="Quick Reports">
          <Space direction="vertical" size="middle" style={{ width: '100%' }}>
            <Button block>Daily Circulation Summary</Button>
            <Button block>Weekly Activity Report</Button>
            <Button block>Monthly Statistics</Button>
            <Button block>Overdue Books List</Button>
            <Button block>Member Registration Report</Button>
          </Space>
        </Card>
      </Space>
    </div>
  )
}

export default ReportsPage