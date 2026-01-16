const fs = require('fs');
const https = require('https');

const backendUrl = 'http://127.0.0.1:8000/health';

https.get(backendUrl, (res) => {
  if (res.statusCode === 200) {
    console.log('✓ 后端服务检查完成');
    process.exit(0);
  } else {
    console.warn('⚠️  后端服务可能未就绪 (状态码: ' + res.statusCode + ')');
    process.exit(0);
  }
}).on('error', (err) => {
  console.warn('⚠️  无法连接到后端服务');
  console.warn('请确保后端服务正在运行:');
  console.warn('  cd backend');
  console.warn('  python -m uvicorn app.main:app --reload');
  process.exit(0); // 不阻止启动
});
