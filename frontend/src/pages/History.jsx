import React from 'react';
import { Card, Empty, Button } from 'antd';
import { FileOutlined } from '@ant-design/icons';

/**
 * 历史页面
 */
function HistoryPage() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <Card title="审核历史">
        <Empty
          icon={<FileOutlined />}
          description="暂无历史记录"
          style={{ paddingTop: '40px', paddingBottom: '40px' }}
        >
          <Button type="primary">开始审核</Button>
        </Empty>
      </Card>
    </div>
  );
}

export default HistoryPage;
