import React from 'react'
import { Form, Input, Select, DatePicker, Switch, Button, Space } from 'antd'
import { useLocalization } from '@/contexts/LocalizationContext'

export interface EntityFormField {
  name: string
  label: string
  type: 'text' | 'number' | 'email' | 'password' | 'textarea' | 'select' | 'date' | 'switch'
  rules?: any[]
  options?: { value: any; label: string }[]
  placeholder?: string
  disabled?: boolean
}

interface EntityFormProps<T = any> {
  fields: EntityFormField[]
  initialValues?: Partial<T>
  onSubmit: (values: T) => Promise<void>
  onCancel?: () => void
  submitText?: string
  cancelText?: string
  loading?: boolean
}

export function EntityForm<T = any>({
  fields,
  initialValues,
  onSubmit,
  onCancel,
  submitText,
  cancelText,
  loading = false,
}: EntityFormProps<T>) {
  const { t } = useLocalization()
  const [form] = Form.useForm()

  const handleSubmit = async (values: T) => {
    try {
      await onSubmit(values)
      form.resetFields()
    } catch (error) {
      console.error('Form submission error:', error)
    }
  }

  const renderField = (field: EntityFormField) => {
    const commonProps = {
      placeholder: field.placeholder || `${t('common.enter')} ${field.label}`,
      disabled: field.disabled,
    }

    switch (field.type) {
      case 'text':
      case 'email':
        return <Input {...commonProps} type={field.type} />

      case 'number':
        return <Input {...commonProps} type="number" />

      case 'password':
        return <Input.Password {...commonProps} />

      case 'textarea':
        return <Input.TextArea {...commonProps} rows={4} />

      case 'select':
        return (
          <Select {...commonProps}>
            {field.options?.map((option) => (
              <Select.Option key={option.value} value={option.value}>
                {option.label}
              </Select.Option>
            ))}
          </Select>
        )

      case 'date':
        return <DatePicker {...commonProps} style={{ width: '100%' }} />

      case 'switch':
        return <Switch disabled={field.disabled} />

      default:
        return <Input {...commonProps} />
    }
  }

  return (
    <Form
      form={form}
      layout="vertical"
      initialValues={initialValues}
      onFinish={handleSubmit}
      autoComplete="off"
    >
      {fields.map((field) => (
        <Form.Item
          key={field.name}
          name={field.name}
          label={field.label}
          rules={field.rules}
          valuePropName={field.type === 'switch' ? 'checked' : 'value'}
        >
          {renderField(field)}
        </Form.Item>
      ))}

      <Form.Item>
        <Space>
          <Button type="primary" htmlType="submit" loading={loading}>
            {submitText || t('common.submit')}
          </Button>
          {onCancel && (
            <Button onClick={onCancel}>
              {cancelText || t('common.cancel')}
            </Button>
          )}
        </Space>
      </Form.Item>
    </Form>
  )
}