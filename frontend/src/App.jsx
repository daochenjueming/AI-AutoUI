import React, { useState, useEffect } from 'react';
import { Layout, Tabs, Button, Space, Drawer, Modal } from 'antd';
import {
  FileImageOutlined,
  SettingOutlined,
  FileTextOutlined,
  HomeOutlined,
  ExclamationCircleOutlined,
} from '@ant-design/icons';
import HomePage from './pages/HomePage';
import ReviewPage from './pages/Review';
import SettingsPage from './pages/Settings';
import HistoryPage from './pages/History';
import { useActivation, useBackendStatus } from './hooks';
import { BackendErrorAlert, BackendStatusIndicator } from './components/common';
import ActivationModal from './components/ActivationModal';
import './App.css';

const { Header, Sider, Content } = Layout;

/**
 * 主应用入口
 */
function App() {
  const { isActivated, activate, loading: activationLoading } = useActivation();
  const { healthy: backendHealthy } = useBackendStatus();
  const [activeTab, setActiveTab] = useState('home');
  const [showActivation, setShowActivation] = useState(false);

  // 如果未激活，显示激活对话框
  useEffect(() => {
    if (!isActivated && !activationLoading && backendHealthy) {
      setShowActivation(true);
    }
  }, [isActivated, activationLoading, backendHealthy]);

  const handleActivate = async (code) => {
    const success = await activate(code);
    if (success) {
      setShowActivation(false);
      return true;
    }
    return false;
  };

  const tabs = [
    {
      key: 'home',
      label: (
        <span>
          <HomeOutlined />
          首页
        </span>
      ),
      children: <HomePage />,
    },
    {
      key: 'review',
      label: (
        <span>
          <FileImageOutlined />
          审核
        </span>
      ),
      children: <ReviewPage />,
    },
    {
      key: 'history',
      label: (
        <span>
          <FileTextOutlined />
          历史
        </span>
      ),
      children: <HistoryPage />,
    },
    {
      key: 'settings',
      label: (
        <span>
          <SettingOutlined />
          设置
        </span>
      ),
      children: <SettingsPage />,
    },
  ];

  return (
    <Layout style={{ height: '100vh', overflow: 'hidden' }}>
      <Header
        style={{
          background: '#fff',
          padding: '0 24px',
          boxShadow: '0 1px 4px rgba(0, 0, 0, 0.08)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: '1px solid #f0f0f0',
        }}
      >
        <div style={{ fontSize: '18px', fontWeight: 'bold' }}>
          🏷️ AI-AutoUI
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <BackendStatusIndicator />
          {isActivated ? (
            <span style={{ fontSize: '12px', color: '#52c41a' }}>已激活</span>
          ) : (
            <Button
              type="primary"
              danger
              size="small"
              onClick={() => setShowActivation(true)}
              icon={<ExclamationCircleOutlined />}
            >
              需要激活
            </Button>
          )}
        </div>
      </Header>

      <Layout style={{ flex: 1, overflow: 'hidden' }}>
        <Content
          style={{
            padding: '24px',
            overflow: 'auto',
            backgroundColor: '#f5f5f5',
          }}
        >
          <BackendErrorAlert />
          <Tabs
            activeKey={activeTab}
            onChange={setActiveTab}
            items={tabs}
            style={{
              backgroundColor: '#fff',
              padding: '16px',
              borderRadius: '8px',
            }}
          />
        </Content>
      </Layout>

      <ActivationModal
        visible={showActivation && !isActivated}
        onClose={() => setShowActivation(false)}
        onActivate={handleActivate}
        loading={activationLoading}
      />
    </Layout>
  );
}

export default App;
