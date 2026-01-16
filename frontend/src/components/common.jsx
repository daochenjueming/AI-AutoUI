import React from 'react';
import { Alert, Spin } from 'antd';
import { ExclamationCircleOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { useBackendStatus } from '../hooks';
import '../styles/global.css';

/**
 * 后端连接状态指示器
 */
export const BackendStatusIndicator = () => {
  const { healthy, loading, error } = useBackendStatus();

  if (loading) {
    return (
      <div className="flex gap-sm" style={{ alignItems: 'center' }}>
        <Spin size="small" />
        <span style={{ fontSize: '12px' }}>检查连接中...</span>
      </div>
    );
  }

  if (!healthy) {
    return (
      <div className="flex gap-sm" style={{ alignItems: 'center', color: '#ff4d4f' }}>
        <ExclamationCircleOutlined />
        <span style={{ fontSize: '12px' }}>后端不可用</span>
      </div>
    );
  }

  return (
    <div className="flex gap-sm" style={{ alignItems: 'center', color: '#52c41a' }}>
      <CheckCircleOutlined />
      <span style={{ fontSize: '12px' }}>后端就绪</span>
    </div>
  );
};

/**
 * 后端错误警告
 */
export const BackendErrorAlert = () => {
  const { healthy, error } = useBackendStatus();

  if (healthy) return null;

  return (
    <Alert
      message="后端服务不可用"
      description={
        error ||
        '无法连接到后端服务。请确保后端服务正在运行：python -m backend.app.main'
      }
      type="error"
      showIcon
      closable
      style={{ marginBottom: '16px' }}
    />
  );
};

/**
 * 加载中
 */
export const LoadingScreen = ({ message = '加载中...' }) => (
  <div
    style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      height: '100%',
      gap: '16px',
    }}
  >
    <Spin size="large" />
    <p style={{ color: '#666' }}>{message}</p>
  </div>
);

/**
 * 空状态
 */
export const EmptyState = ({
  icon: Icon,
  title,
  description,
  action,
}) => (
  <div
    style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '48px 24px',
      textAlign: 'center',
      color: '#999',
    }}
  >
    {Icon && <Icon style={{ fontSize: '48px', marginBottom: '16px' }} />}
    <h3 style={{ margin: '8px 0', color: '#333' }}>{title}</h3>
    <p style={{ margin: '8px 0 16px' }}>{description}</p>
    {action}
  </div>
);

/**
 * 卡片容器
 */
export const Card = ({ children, title, extra, className = '', ...props }) => (
  <div
    className={`card ${className}`}
    style={{
      backgroundColor: '#fff',
      borderRadius: '8px',
      boxShadow: '0 1px 2px 0 rgba(0,0,0,0.03), 0 1px 6px -1px rgba(0,0,0,0.02), 0 2px 4px 0 rgba(0,0,0,0.02)',
      padding: '16px',
      ...props.style,
    }}
    {...props}
  >
    {title && (
      <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3 style={{ margin: 0, fontSize: '16px', fontWeight: '600' }}>{title}</h3>
        {extra}
      </div>
    )}
    {children}
  </div>
);

/**
 * 按钮组
 */
export const ButtonGroup = ({ children, className = '', ...props }) => (
  <div
    className={`button-group ${className}`}
    style={{
      display: 'flex',
      gap: '8px',
      ...props.style,
    }}
    {...props}
  >
    {children}
  </div>
);

export default BackendStatusIndicator;
