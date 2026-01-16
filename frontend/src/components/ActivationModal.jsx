import { Modal, Form, Input, Button, Space, message } from 'antd';
import { LockOutlined } from '@ant-design/icons';

/**
 * 激活对话框组件
 */
function ActivationModal({ visible, onClose, onActivate, loading }) {
  const [form] = Form.useForm();

  const handleSubmit = async (values) => {
    try {
      const success = await onActivate(values.code);
      if (success) {
        form.resetFields();
        message.success('激活成功！');
      } else {
        message.error('激活失败，请检查激活码');
      }
    } catch (error) {
      message.error(error.message || '激活失败');
    }
  };

  return (
    <Modal
      title={
        <span>
          <LockOutlined /> 应用激活
        </span>
      }
      visible={visible}
      onCancel={onClose}
      footer={null}
      closable={false}
      maskClosable={false}
      width={400}
    >
      <Form form={form} layout="vertical" onFinish={handleSubmit}>
        <Form.Item
          label="激活码"
          name="code"
          rules={[{ required: true, message: '请输入激活码' }]}
        >
          <Input placeholder="请输入您的激活码" disabled={loading} />
        </Form.Item>

        <Form.Item>
          <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
            <Button onClick={onClose} disabled={loading}>
              取消
            </Button>
            <Button type="primary" htmlType="submit" loading={loading}>
              激活
            </Button>
          </Space>
        </Form.Item>

        <div
          style={{
            padding: '12px',
            backgroundColor: '#f0f5ff',
            borderRadius: '4px',
            fontSize: '12px',
            color: '#666',
            marginTop: '16px',
          }}
        >
          <p style={{ margin: '0 0 8px 0' }}>
            <strong>首次使用?</strong>
          </p>
          <p style={{ margin: 0 }}>
            请输入您收到的激活码进行激活。如果您没有激活码，请联系销售团队。
          </p>
        </div>
      </Form>
    </Modal>
  );
}

export default ActivationModal;
