const fs = require('fs');
const path = require('path');
const FormData = require('form-data');
const axios = require('axios');

// 创建一个简单的GIF测试文件（1x1像素的透明GIF）
const createTestGif = () => {
  // 这是一个最小的GIF文件（1x1像素，透明）
  const gifBuffer = Buffer.from([
    0x47, 0x49, 0x46, 0x38, 0x39, 0x61,  // GIF89a
    0x01, 0x00, 0x01, 0x00,              // 1x1像素
    0x80, 0x00, 0x00,                    // 调色板信息
    0x00, 0x00, 0x00, 0x2c, 0x00, 0x00, 0x00, 0x00,
    0x01, 0x00, 0x01, 0x00, 0x00, 0x02, 0x02, 0x44,
    0x01, 0x00, 0x3b
  ]);
  
  return gifBuffer;
};

// 测试GIF文件上传
async function testGifUpload() {
  try {
    console.log('🚀 开始测试GIF文件上传功能...');
    
    // 创建测试GIF文件
    const gifBuffer = createTestGif();
    const testGifPath = path.join(__dirname, 'test.gif');
    fs.writeFileSync(testGifPath, gifBuffer);
    
    console.log('✅ 测试GIF文件已创建:', testGifPath);
    
    // 创建FormData
    const formData = new FormData();
    formData.append('images', fs.createReadStream(testGifPath));
    formData.append('modelId', 'test-model-' + Date.now());
    formData.append('name', '测试模型');
    formData.append('description', 'GIF格式测试');
    formData.append('architecture', 'resnet18');
    formData.append('epochs', '10');
    formData.append('batchSize', '16');
    
    console.log('📤 发送GIF文件上传请求...');
    
    // 发送请求到训练API
    const response = await axios.post('http://localhost:3000/api/training', formData, {
      headers: {
        ...formData.getHeaders(),
      },
      timeout: 10000,
    });
    
    console.log('✅ GIF文件上传成功！');
    console.log('📊 响应数据:', JSON.stringify(response.data, null, 2));
    
    // 清理测试文件
    fs.unlinkSync(testGifPath);
    console.log('🧹 测试文件已清理');
    
  } catch (error) {
    console.error('❌ GIF文件上传测试失败:');
    
    if (error.response) {
      console.error('📊 服务器响应:', error.response.status, error.response.data);
    } else if (error.request) {
      console.error('🌐 网络错误:', error.message);
      console.log('💡 请确保后端服务器正在运行: npm run dev (在backend目录中)');
    } else {
      console.error('⚡ 请求配置错误:', error.message);
    }
    
    // 清理测试文件（如果存在）
    const testGifPath = path.join(__dirname, 'test.gif');
    if (fs.existsSync(testGifPath)) {
      fs.unlinkSync(testGifPath);
    }
  }
}

// 运行测试
testGifUpload();