import React, { useState } from 'react';
import { Card, Button, Upload, Space, message, Progress } from 'antd';
import { UploadOutlined, FolderOutlined } from '@ant-design/icons';
import { useOcr, useFileDialog, useNotification } from '../hooks';
import { EmptyState } from './common';

/**
 * 主页
 */
function HomePage() {
  const { processImage, loading, error } = useOcr();
  const { selectFiles, selectFolder } = useFileDialog();
  const { success, error: errorMsg } = useNotification();
  const [uploadProgress, setUploadProgress] = useState(0);

  const handleFileSelect = async (file) => {
    try {
      setUploadProgress(0);
      const result = await processImage(file);
      success('处理成功', `文件 ${file.name} 已处理`);
      setUploadProgress(100);
    } catch (err) {
      errorMsg('处理失败', err.message);
    }
  };

  const handleBatchProcess = async () => {
    try {
      const files = await selectFiles();
      if (!files || files.length === 0) return;

      success('提示', `已选择 ${files.length} 个文件，开始处理`);

      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        try {
          await processImage(file);
          setUploadProgress(Math.round(((i + 1) / files.length) * 100));
        } catch (err) {
          errorMsg(`处理失败: ${file.name}`, err.message);
        }
      }

      success('完成', '批量处理完成');
    } catch (err) {
      errorMsg('操作失败', err.message);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <Card title="快速开始" style={{ flex: 1 }}>
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '24px',
            padding: '40px 0',
          }}
        >
          <h2>上传食品标签图片</h2>
          <p style={{ color: '#666', textAlign: 'center', maxWidth: '600px' }}>
            支持 JPG、PNG、BMP、TIFF 等格式的图片。上传后会自动进行 OCR
            识别、字段提取和合规性检查。
          </p>

          <Space direction="vertical" style={{ width: '100%', maxWidth: '400px' }}>
            <Upload
              accept="image/*"
              maxCount={1}
              showUploadList={false}
              beforeUpload={(file) => {
                handleFileSelect(file);
                return false;
              }}
            >
              <Button
                type="primary"
                size="large"
                icon={<UploadOutlined />}
                block
                loading={loading}
              >
                选择单个图片
              </Button>
            </Upload>

            <Button
              size="large"
              icon={<FolderOutlined />}
              block
              onClick={handleBatchProcess}
              loading={loading}
            >
              批量处理文件夹
            </Button>
          </Space>

          {uploadProgress > 0 && uploadProgress < 100 && (
            <Progress
              type="circle"
              percent={uploadProgress}
              style={{ marginTop: '16px' }}
            />
          )}

          {error && (
            <div style={{ color: '#ff4d4f', textAlign: 'center' }}>{error}</div>
          )}
        </div>
      </Card>

      <Card title="功能说明">
        <ul style={{ lineHeight: '1.8' }}>
          <li>
            <strong>OCR 识别</strong>：使用 PaddleOCR 进行高精度中文文字识别
          </li>
          <li>
            <strong>字段提取</strong>
            ：自动识别产品名、品牌、成分、过敏原、净含量、生产日期等关键字段
          </li>
          <li>
            <strong>合规检查</strong>：对照食品标签行业规范进行自动检查
          </li>
          <li>
            <strong>证据高亮</strong>：在原图上高亮显示识别和判定依据
          </li>
          <li>
            <strong>人工复核</strong>：支持手动编辑和确认识别结果
          </li>
          <li>
            <strong>报告导出</strong>：生成 PDF、CSV 等格式的检查报告
          </li>
        </ul>
      </Card>
    </div>
  );
}

export default HomePage;
