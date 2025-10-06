// 简单的API测试脚本
import axios from 'axios';

const API_BASE = 'http://localhost:3000/api';

async function testAPI() {
  console.log('🧪 开始API测试...\n');
  
  try {
    // 测试健康检查端点
    console.log('1. 测试健康检查...');
    const healthResponse = await axios.get('http://localhost:3000/health');
    console.log('✅ 健康检查通过:', healthResponse.data);
    
    // 测试模型API
    console.log('\n2. 测试模型API...');
    const modelsResponse = await axios.get(`${API_BASE}/models`);
    console.log('✅ 模型API响应:', modelsResponse.data);
    
    // 测试训练API
    console.log('\n3. 测试训练API...');
    const trainingResponse = await axios.get(`${API_BASE}/training`);
    console.log('✅ 训练API响应:', trainingResponse.data);
    
    console.log('\n🎉 所有API测试通过！');
    
  } catch (error) {
    console.error('❌ API测试失败:', error.message);
    if (error.response) {
      console.error('响应状态:', error.response.status);
      console.error('响应数据:', error.response.data);
    }
  }
}

// 如果直接运行此文件
if (import.meta.url === `file://${process.cwd()}/test-api.js`) {
  testAPI();
}

export { testAPI };