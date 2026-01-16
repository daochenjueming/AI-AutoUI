import React, { useState } from 'react';
import { Card, Form, Select, Input, Button, Space, message, Switch } from 'antd';
import { TestOutlined, SaveOutlined } from '@ant-design/icons';
import { useLlmConfig, useNotification } from '../hooks';

/**
 * 设置页面
 */
function SettingsPage() {
  const [form] = Form.useForm();
  const { config, loading, saveConfig, testConnection } = useLlmConfig();
  const { success, error: showError } = useNotification();
  const [testing, setTesting] = useState(false);

  const handleSave = async (values) => {
    try {
      await saveConfig(values);
      success('保存成功', 'LLM 配置已保存');
    } catch (err) {
      showError('保存失败', err.message);
    }
  };

  const handleTest = async () => {
    try {
      setTesting(true);
      const values = form.getFieldsValue();
      const connected = await testConnection(values);
      if (connected) {
        success('连接成功', '已成功连接到 LLM 服务');
      } else {
        showError('连接失败', '无法连接到 LLM 服务');
      }
    } catch (err) {
      showError('测试失败', err.message);
    } finally {
      setTesting(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <Card title="LLM 配置" loading={loading}>
        <Form
          form={form}
          layout="vertical"
          initialValues={config || {}}
          onFinish={handleSave}
        >
          <Form.Item
            label="启用 LLM"
            name="enabled"
            valuePropName="checked"
            initialValue={false}
          >
            <Switch />
          </Form.Item>

          <Form.Item
            label="提供商"
            name="provider"
            rules={[{ required: true, message: '请选择提供商' }]}
          >
            <Select
              placeholder="选择 LLM 提供商"
              options={[
                { label: 'OpenAI', value: 'openai' },
                { label: 'Azure OpenAI', value: 'azure' },
                { label: 'Ollama (本地)', value: 'ollama' },
                { label: '文心 ERNIE (百度)', value: 'baidu' },
              ]}
            />
          </Form.Item>

          <Form.Item noStyle shouldUpdate={(prevValues, currentValues) => prevValues.provider !== currentValues.provider}>
            {({ getFieldValue }) => {
              const provider = getFieldValue('provider');

              if (provider === 'openai') {
                return (
                  <>
                    <Form.Item
                      label="API Key"
                      name="api_key"
                      rules={[{ required: true, message: '请输入 API Key' }]}
                    >
                      <Input.Password placeholder="sk-..." />
                    </Form.Item>
                    <Form.Item
                      label="Model"
                      name="model"
                      initialValue="gpt-3.5-turbo"
                    >
                      <Input placeholder="gpt-3.5-turbo" />
                    </Form.Item>
                  </>
                );
              }

              if (provider === 'azure') {
                return (
                  <>
                    <Form.Item
                      label="API Endpoint"
                      name="api_endpoint"
                      rules={[{ required: true, message: '请输入端点' }]}
                    >
                      <Input placeholder="https://xxx.openai.azure.com/" />
                    </Form.Item>
                    <Form.Item
                      label="API Key"
                      name="api_key"
                      rules={[{ required: true, message: '请输入 API Key' }]}
                    >
                      <Input.Password placeholder="xxx" />
                    </Form.Item>
                    <Form.Item
                      label="Deployment Name"
                      name="deployment_name"
                      rules={[{ required: true, message: '请输入部署名称' }]}
                    >
                      <Input placeholder="gpt-35-turbo" />
                    </Form.Item>
                  </>
                );
              }

              if (provider === 'ollama') {
                return (
                  <>
                    <Form.Item
                      label="服务地址"
                      name="base_url"
                      initialValue="http://localhost:11434"
                    >
                      <Input placeholder="http://localhost:11434" />
                    </Form.Item>
                    <Form.Item
                      label="模型名称"
                      name="model"
                      initialValue="llama2"
                    >
                      <Input placeholder="llama2" />
                    </Form.Item>
                  </>
                );
              }

              if (provider === 'baidu') {
                return (
                  <>
                    <Form.Item
                      label="API Key"
                      name="api_key"
                      rules={[{ required: true, message: '请输入 API Key' }]}
                    >
                      <Input.Password placeholder="xxx" />
                    </Form.Item>
                    <Form.Item
                      label="Secret Key"
                      name="secret_key"
                      rules={[{ required: true, message: '请输入 Secret Key' }]}
                    >
                      <Input.Password placeholder="xxx" />
                    </Form.Item>
                  </>
                );
              }

              return null;
            }}
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                icon={<SaveOutlined />}
                loading={loading}
              >
                保存配置
              </Button>
              <Button
                icon={<TestOutlined />}
                onClick={handleTest}
                loading={testing}
              >
                测试连接
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>

      <Card title="规则管理">
        <p style={{ color: '#666', marginBottom: '16px' }}>
          管理食品标签检查规则。您可以导入自定义规则或导出当前规则。
        </p>
        <Space>
          <Button type="primary">导入规则</Button>
          <Button>导出规则</Button>
        </Space>
      </Card>

      <Card title="关于">
        <ul style={{ lineHeight: '2' }}>
          <li>
            <strong>应用</strong>：AI-AutoUI v0.1
          </li>
          <li>
            <strong>平台</strong>：Windows 10/11
          </li>
          <li>
            <strong>类型</strong>：企业食品标签审核助手
          </li>
          <li>
            <strong>授权</strong>：Proprietary
          </li>
        </ul>
      </Card>
    </div>
  );
}

export default SettingsPage;
