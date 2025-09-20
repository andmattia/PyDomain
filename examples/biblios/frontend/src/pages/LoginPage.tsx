import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Form, Input, Button, Card, Typography, message } from 'antd'
import { UserOutlined, LockOutlined, BookOutlined } from '@ant-design/icons'
import './LoginPage.css'

const { Title, Text } = Typography

const LoginPage: React.FC = () => {
  const navigate = useNavigate()
  const [form] = Form.useForm()

  const onFinish = async (values: any) => {
    try {
      // For demo purposes, accept any credentials
      localStorage.setItem('token', 'demo-token')
      message.success('Login successful!')
      navigate('/dashboard')
    } catch (error) {
      message.error('Login failed. Please try again.')
    }
  }

  const handleDemoLogin = (email: string) => {
    form.setFieldsValue({ username: email, password: 'Demo123!' })
    form.submit()
  }

  return (
    <div className="login-page" style={{
      minHeight: '100vh',
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
    }}>
      <Card style={{ width: 400, boxShadow: '0 4px 20px rgba(0,0,0,0.1)' }}>
        <div style={{ textAlign: 'center', marginBottom: 30 }}>
          <BookOutlined style={{ fontSize: 48, color: '#1890ff' }} />
          <Title level={2} style={{ margin: '16px 0 8px' }}>Biblios</Title>
          <Text type="secondary">Library Management System</Text>
        </div>

        <Form
          form={form}
          name="login"
          onFinish={onFinish}
          autoComplete="off"
          layout="vertical"
        >
          <Form.Item
            name="username"
            rules={[{ required: true, message: 'Please enter your email!' }]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="Email"
              size="large"
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: 'Please enter your password!' }]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="Password"
              size="large"
            />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" block size="large">
              Login
            </Button>
          </Form.Item>
        </Form>

        <div style={{ marginTop: 20, padding: '20px 0', borderTop: '1px solid #f0f0f0' }}>
          <Text type="secondary" style={{ display: 'block', marginBottom: 12 }}>
            Demo Accounts:
          </Text>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <Button
              size="small"
              onClick={() => handleDemoLogin('admin@biblios.com')}
            >
              Login as Librarian
            </Button>
            <Button
              size="small"
              onClick={() => handleDemoLogin('john.doe@example.com')}
            >
              Login as Member
            </Button>
          </div>
        </div>
      </Card>
    </div>
  )
}

export default LoginPage