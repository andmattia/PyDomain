import React, { useState } from 'react'
import {
  Table, Button, Space, Input, Select, Tag, Modal, Form,
  message, Popconfirm, Card, Row, Col, Statistic
} from 'antd'
import {
  PlusOutlined, EditOutlined, DeleteOutlined,
  SearchOutlined, BookOutlined
} from '@ant-design/icons'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { bookService } from '../services/book.service'
import type { Book, BookSearchParams } from '../types/book'

const { Search } = Input

const BooksPage: React.FC = () => {
  const queryClient = useQueryClient()
  const [searchParams, setSearchParams] = useState<BookSearchParams>({
    skip: 0,
    maxResultCount: 10
  })
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [editingBook, setEditingBook] = useState<Book | null>(null)
  const [form] = Form.useForm()

  // Fetch books
  const { data, isLoading } = useQuery({
    queryKey: ['books', searchParams],
    queryFn: () => bookService.searchBooks(searchParams),
  })

  // Create/Update mutation
  const saveMutation = useMutation({
    mutationFn: (values: any) => {
      if (editingBook) {
        return bookService.updateBook(editingBook.id, values)
      }
      return bookService.createBook(values)
    },
    onSuccess: () => {
      message.success(`Book ${editingBook ? 'updated' : 'created'} successfully`)
      queryClient.invalidateQueries({ queryKey: ['books'] })
      handleCloseModal()
    },
    onError: (error: any) => {
      message.error(error.response?.data?.detail || 'An error occurred')
    }
  })

  // Delete mutation
  const deleteMutation = useMutation({
    mutationFn: bookService.deleteBook,
    onSuccess: () => {
      message.success('Book deleted successfully')
      queryClient.invalidateQueries({ queryKey: ['books'] })
    },
    onError: (error: any) => {
      message.error(error.response?.data?.detail || 'Failed to delete book')
    }
  })

  const handleOpenModal = (book?: Book) => {
    setEditingBook(book || null)
    if (book) {
      form.setFieldsValue(book)
    } else {
      form.resetFields()
    }
    setIsModalOpen(true)
  }

  const handleCloseModal = () => {
    setIsModalOpen(false)
    setEditingBook(null)
    form.resetFields()
  }

  const handleSubmit = (values: any) => {
    saveMutation.mutate(values)
  }

  const handleDelete = (id: string) => {
    deleteMutation.mutate(id)
  }

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      available: 'green',
      checked_out: 'orange',
      reserved: 'blue',
      lost: 'red',
      damaged: 'red',
      in_repair: 'yellow',
    }
    return colors[status] || 'default'
  }

  const columns = [
    {
      title: 'ISBN',
      dataIndex: 'isbn',
      key: 'isbn',
      width: 150,
    },
    {
      title: 'Title',
      dataIndex: 'title',
      key: 'title',
      sorter: true,
    },
    {
      title: 'Author',
      dataIndex: 'author',
      key: 'author',
      sorter: true,
    },
    {
      title: 'Category',
      dataIndex: 'category',
      key: 'category',
      filters: [
        { text: 'Fiction', value: 'Fiction' },
        { text: 'Non-Fiction', value: 'Non-Fiction' },
        { text: 'Science', value: 'Science' },
        { text: 'History', value: 'History' },
        { text: 'Technology', value: 'Technology' },
      ],
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={getStatusColor(status)}>
          {status.replace('_', ' ').toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Available',
      key: 'availability',
      render: (_: any, record: Book) => (
        <span>{record.availableCopies} / {record.totalCopies}</span>
      ),
    },
    {
      title: 'Actions',
      key: 'actions',
      width: 150,
      render: (_: any, record: Book) => (
        <Space>
          <Button
            icon={<EditOutlined />}
            size="small"
            onClick={() => handleOpenModal(record)}
          />
          <Popconfirm
            title="Are you sure you want to delete this book?"
            onConfirm={() => handleDelete(record.id)}
            okText="Yes"
            cancelText="No"
          >
            <Button
              icon={<DeleteOutlined />}
              size="small"
              danger
            />
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="Total Books"
              value={data?.totalCount || 0}
              prefix={<BookOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Available"
              value={data?.items?.filter(b => b.status === 'available').length || 0}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Checked Out"
              value={data?.items?.filter(b => b.status === 'checked_out').length || 0}
              valueStyle={{ color: '#cf1322' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Reserved"
              value={data?.items?.filter(b => b.status === 'reserved').length || 0}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
      </Row>

      <Card>
        <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
          <Space>
            <Search
              placeholder="Search by title, author, or ISBN"
              onSearch={(value) => setSearchParams({ ...searchParams, title: value })}
              style={{ width: 300 }}
              enterButton={<SearchOutlined />}
            />
            <Select
              placeholder="Filter by category"
              style={{ width: 200 }}
              allowClear
              onChange={(value) => setSearchParams({ ...searchParams, category: value })}
            >
              <Select.Option value="Fiction">Fiction</Select.Option>
              <Select.Option value="Non-Fiction">Non-Fiction</Select.Option>
              <Select.Option value="Science">Science</Select.Option>
              <Select.Option value="History">History</Select.Option>
              <Select.Option value="Technology">Technology</Select.Option>
            </Select>
          </Space>

          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => handleOpenModal()}
          >
            Add Book
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={data?.items || []}
          rowKey="id"
          loading={isLoading}
          pagination={{
            current: (searchParams.skip / searchParams.maxResultCount) + 1,
            pageSize: searchParams.maxResultCount,
            total: data?.totalCount || 0,
            showSizeChanger: true,
            showTotal: (total) => `Total ${total} items`,
            onChange: (page, pageSize) => {
              setSearchParams({
                ...searchParams,
                skip: (page - 1) * pageSize,
                maxResultCount: pageSize
              })
            }
          }}
        />
      </Card>

      <Modal
        title={editingBook ? 'Edit Book' : 'Add New Book'}
        open={isModalOpen}
        onCancel={handleCloseModal}
        footer={null}
        width={700}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="isbn"
                label="ISBN"
                rules={[{ required: true, message: 'Please enter ISBN' }]}
              >
                <Input disabled={!!editingBook} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="title"
                label="Title"
                rules={[{ required: true, message: 'Please enter title' }]}
              >
                <Input />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="author"
                label="Author"
                rules={[{ required: true, message: 'Please enter author' }]}
              >
                <Input />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="publisher"
                label="Publisher"
                rules={[{ required: true, message: 'Please enter publisher' }]}
              >
                <Input />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={8}>
              <Form.Item
                name="publicationYear"
                label="Publication Year"
                rules={[{ required: true, message: 'Please enter year' }]}
              >
                <Input type="number" />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="category"
                label="Category"
                rules={[{ required: true, message: 'Please select category' }]}
              >
                <Select>
                  <Select.Option value="Fiction">Fiction</Select.Option>
                  <Select.Option value="Non-Fiction">Non-Fiction</Select.Option>
                  <Select.Option value="Science">Science</Select.Option>
                  <Select.Option value="History">History</Select.Option>
                  <Select.Option value="Technology">Technology</Select.Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="totalCopies"
                label="Total Copies"
                initialValue={1}
              >
                <Input type="number" min={1} />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="location" label="Location">
                <Input placeholder="e.g., Shelf A-12" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="language" label="Language" initialValue="English">
                <Input />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="description" label="Description">
            <Input.TextArea rows={3} />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={handleCloseModal}>Cancel</Button>
              <Button type="primary" htmlType="submit" loading={saveMutation.isPending}>
                {editingBook ? 'Update' : 'Create'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default BooksPage