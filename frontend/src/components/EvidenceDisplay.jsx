import React, { useState } from 'react';
import { Card, List, Tag, Button, Space, Descriptions, Image, Tooltip } from 'antd';
import { CheckCircleOutlined, CloseCircleOutlined, HighlightOutlined } from '@ant-design/icons';

/**
 * 证据高亮组件 - 在图片上绘制边界框
 */
export const EvidenceHighlight = ({ imageUrl, highlights = [], onHighlightSelect }) => {
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const canvasRef = React.useRef(null);

  React.useEffect(() => {
    if (!canvasRef.current || !imageUrl) return;

    const img = new Image();
    img.onload = () => {
      const canvas = canvasRef.current;
      canvas.width = img.width;
      canvas.height = img.height;
      const ctx = canvas.getContext('2d');

      // 绘制原图
      ctx.drawImage(img, 0, 0);

      // 绘制高亮框
      highlights.forEach((highlight, idx) => {
        const isSelected = idx === selectedIndex;
        ctx.strokeStyle = isSelected ? '#ff4d4f' : '#1890ff';
        ctx.lineWidth = isSelected ? 3 : 2;
        ctx.fillStyle = isSelected ? 'rgba(255, 77, 79, 0.1)' : 'rgba(24, 144, 255, 0.1)';

        const { bbox } = highlight;
        ctx.fillRect(bbox[0], bbox[1], bbox[2] - bbox[0], bbox[3] - bbox[1]);
        ctx.strokeRect(bbox[0], bbox[1], bbox[2] - bbox[0], bbox[3] - bbox[1]);
      });
    };
    img.src = imageUrl;
  }, [imageUrl, highlights, selectedIndex]);

  const handleCanvasClick = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    // 检查点击是否在某个高亮框内
    for (let i = 0; i < highlights.length; i++) {
      const { bbox } = highlights[i];
      if (
        x >= bbox[0] &&
        x <= bbox[2] &&
        y >= bbox[1] &&
        y <= bbox[3]
      ) {
        setSelectedIndex(i);
        onHighlightSelect?.(i);
        return;
      }
    }

    setSelectedIndex(-1);
  };

  return (
    <div style={{ position: 'relative', width: '100%', textAlign: 'center' }}>
      <canvas
        ref={canvasRef}
        onClick={handleCanvasClick}
        style={{
          maxWidth: '100%',
          cursor: 'pointer',
          border: '1px solid #d9d9d9',
          borderRadius: '4px',
        }}
      />
      <p style={{ marginTop: '8px', fontSize: '12px', color: '#666' }}>
        点击图片上的框来查看对应的字段
      </p>
    </div>
  );
};

/**
 * 字段提取结果显示
 */
export const FieldExtractResult = ({ result, imageUrl }) => {
  const [selectedField, setSelectedField] = useState(null);

  if (!result) {
    return <div style={{ textAlign: 'center', color: '#999' }}>暂无结果</div>;
  }

  const { fields = {}, issues = [] } = result;

  // 为每个字段生成高亮框
  const highlights = Object.entries(fields).map(([key, value]) => ({
    name: key,
    text: typeof value === 'string' ? value : JSON.stringify(value),
    bbox: value.bbox || [0, 0, 100, 100],
  }));

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      {/* 图片和高亮 */}
      {imageUrl && (
        <Card title="证据位置" size="small">
          <EvidenceHighlight
            imageUrl={imageUrl}
            highlights={highlights}
            onHighlightSelect={(idx) => setSelectedField(highlights[idx])}
          />
        </Card>
      )}

      {/* 字段列表 */}
      <Card title="提取的字段" size="small">
        <List
          dataSource={highlights}
          renderItem={(item, idx) => (
            <List.Item
              key={idx}
              style={{
                padding: '8px 0',
                backgroundColor:
                  selectedField?.name === item.name ? '#f0f5ff' : 'transparent',
                paddingLeft: '12px',
              }}
            >
              <List.Item.Meta
                title={<strong>{item.name}</strong>}
                description={
                  <div style={{ wordBreak: 'break-all' }}>{item.text}</div>
                }
              />
            </List.Item>
          )}
        />
      </Card>

      {/* 合规问题 */}
      {issues.length > 0 && (
        <Card title={`检查问题 (${issues.length})`} size="small">
          <List
            dataSource={issues}
            renderItem={(issue, idx) => (
              <List.Item key={idx}>
                <Tag color="error" icon={<CloseCircleOutlined />}>
                  {issue.rule}
                </Tag>
                <span style={{ marginLeft: '8px' }}>{issue.message}</span>
              </List.Item>
            )}
          />
        </Card>
      )}

      {issues.length === 0 && (
        <Card size="small">
          <div style={{ textAlign: 'center', padding: '24px 0' }}>
            <CheckCircleOutlined
              style={{ fontSize: '32px', color: '#52c41a', marginBottom: '8px' }}
            />
            <p style={{ color: '#52c41a' }}>✓ 未发现合规问题</p>
          </div>
        </Card>
      )}
    </div>
  );
};

/**
 * 结果操作栏
 */
export const ResultActions = ({ onReview, onExport, onDelete, loading }) => {
  return (
    <Card size="small" style={{ marginBottom: '16px' }}>
      <Space>
        <Button type="primary" onClick={onReview} loading={loading}>
          人工复核
        </Button>
        <Button onClick={onExport} loading={loading}>
          导出报告
        </Button>
        <Button danger onClick={onDelete} loading={loading}>
          删除
        </Button>
      </Space>
    </Card>
  );
};

export default EvidenceHighlight;
