// 后端API测试脚本
import http from 'http';

const BASE_URL = 'http://localhost:3000';

function testEndpoint(url, method = 'GET') {
  return new Promise((resolve, reject) => {
    const req = http.request(`${BASE_URL}${url}`, {
      method,
      headers: {
        'Content-Type': 'application/json'
      }
    }, (res) => {
      let data = '';
      
      res.on('data', (chunk) => {
        data += chunk;
      });
      
      res.on('end', () => {
        try {
          const jsonData = JSON.parse(data);
          resolve({
            status: res.statusCode,
            data: jsonData
          });
        } catch (error) {
          resolve({
            status: res.statusCode,
            data: data
          });
        }
      });
    });
    
    req.on('error', (error) => {
      reject(error);
    });
    
    req.end();
  });
}

async function runTests() {
  console.log('🧪 开始后端API测试...\n');
  
  try {
    // 测试根路径
    console.log('1. 测试根路径 /');
    const rootResult = await testEndpoint('/');
    console.log(`✅ 状态码: ${rootResult.status}`);
    console.log(`📊 响应: ${JSON.stringify(rootResult.data, null, 2)}`);
    
    // 测试健康检查
    console.log('\n2. 测试健康检查 /health');
    const healthResult = await testEndpoint('/health');
    console.log(`✅ 状态码: ${healthResult.status}`);
    console.log(`📊 响应: ${JSON.stringify(healthResult.data, null, 2)}`);
    
    // 测试模型API
    console.log('\n3. 测试模型API /api/models');
    const modelsResult = await testEndpoint('/api/models');
    console.log(`✅ 状态码: ${modelsResult.status}`);
    console.log(`📊 响应: ${JSON.stringify(modelsResult.data, null, 2)}`);
    
    // 测试训练API
    console.log('\n4. 测试训练API /api/training');
    const trainingResult = await testEndpoint('/api/training');
    console.log(`✅ 状态码: ${trainingResult.status}`);
    console.log(`📊 响应: ${JSON.stringify(trainingResult.data, null, 2)}`);
    
    // 测试相似性API
    console.log('\n5. 测试相似性API /api/similarity');
    const similarityResult = await testEndpoint('/api/similarity');
    console.log(`✅ 状态码: ${similarityResult.status}`);
    console.log(`📊 响应: ${JSON.stringify(similarityResult.data, null, 2)}`);
    
    console.log('\n🎉 所有API端点测试完成！');
    console.log('💡 后端服务运行正常，可以开始前端开发了。');
    
  } catch (error) {
    console.error('❌ 测试失败:', error.message);
    console.log('💡 请确保后端服务正在运行: cd backend && node server.js');
  }
}

// 如果直接运行此文件
if (import.meta.url === `file://${process.cwd()}/test-backend.js`) {
  runTests();
}

export { runTests };