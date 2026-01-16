import React, { useState, useEffect } from 'react';
import { Card, Table, Button, Space, Modal, Image, Drawer, Descriptions, message, Empty } from 'antd';
import { DeleteOutlined, EyeOutlined, DownloadOutlined } from '@ant-design/icons';
import * as apiService from '../services/api';
import { useNotification } from '../hooks';
import { FieldExtractResult, ResultActions } from '../components/EvidenceDisplay';

/**
 * 审核页面 - 显示当前处理结果
 */
function ReviewPage() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedResult, setSelectedResult] = useState(null);
  const [drawerVisible, setDrawerVisible] = useState(false);
  const { success, error: showError } = useNotification();

  useEffect(() => {
    fetchResults();
  }, []);

  const fetchResults = async () => {
    try {
      setLoading(true);
      const data = await apiService.getAuditLogs({ limit: 100 });
      setResults(data.logs || []);
    } catch (err) {
      showError('加载失败', err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleView = (record) => {
    setSelectedResult(record);
    setDrawerVisible(true);
  };

  const handleExport = async (record) => {
    try {
      message.loading({ content: '导出中...' });
      const blob = await apiService.exportResults('pdf');
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `report-${record.id}.pdf`;
      a.click();
      success('导出成功', '报告已保存');
    } catch (err) {
      showError('导出失败', err.message);
    }
  };

  const columns = [
    {
      title: '时间',
      dataIndex: 'timestamp',
      key: 'timestamp',
      width: 180,
      render: (timestamp) => new Date(timestamp).toLocaleString('zh-CN'),
    },
    {
      title: '文件名',
      dataIndex: 'filename',
      key: 'filename',
      ellipsis: true,
    },
    {
      title: '问题数',
      dataIndex: ['result', 'issues_count'],
      key: 'issues_count',
      width: 80,
      render: (count) => <span style={{ color: count > 0 ? '#ff4d4f' : '#52c41a' }}>{count || 0}</span>,
    },
    {
      title: '操作',
      key: 'actions',
      width: 150,
      render: (_, record) => (
        <Space size="small">
          <Button
            type="text"
            size="small"
            icon={<EyeOutlined />}
            onClick={() => handleView(record)}
          >
            查看
          </Button>
          <Button
            type="text"
            size="small"
            icon={<DownloadOutlined />}
            onClick={() => handleExport(record)}
          >
            导出
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <Card
        title="处理结果"
        extra={
          <Button type="primary" onClick={fetchResults} loading={loading}>
            刷新
          </Button>
        }
      >
        {results.length === 0 ? (
          <Empty description="暂无处理结果" />
        ) : (
          <Table
            columns={columns}
            dataSource={results}
            loading={loading}
            rowKey="id"
            pagination={{ pageSize: 20 }}
            scroll={{ x: true }}
          />
        )}
      </Card>

      <Drawer
        title="处理结果详情"
        placement="right"
        onClose={() => setDrawerVisible(false)}
        open={drawerVisible}
        width={700}
      >
        {selectedResult && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <Descriptions column={2} size="small" bordered>
              <Descriptions.Item label="时间" span={2}>
                {new Date(selectedResult.timestamp).toLocaleString('zh-CN')}
              </Descriptions.Item>
              <Descriptions.Item label="文件">
                {selectedResult.filename}
              </Descriptions.Item>
              <Descriptions.Item label="状态">
                {selectedResult.status || '完成'}
              </Descriptions.Item>
            </Descriptions>

            <FieldExtractResult
              result={selectedResult.result}
              imageUrl={selectedResult.result?.image_path}
            />

            <ResultActions
              onReview={() => message.info('人工复核功能开发中')}
              onExport={() => handleExport(selectedResult)}
              onDelete={() => message.info('删除功能开发中')}
            />
          </div>
        )}
      </Drawer>
    </div>
  );
}

export default ReviewPage;
