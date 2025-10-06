const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

// 创建一个简单的测试图片
function createTestImage() {
  // 创建一个1x1像素的PNG图片
  const pngBuffer = Buffer.from([
    0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,  // PNG signature
    0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,  // IHDR chunk
    0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,  // 1x1 pixels
    0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,
    0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,
    0x54, 0x08, 0x5B, 0x63, 0xF8, 0x0F, 0x00, 0x00,
    0x02, 0x00, 0x01, 0xE2, 0x21, 0xBC, 0x33, 0x00,
    0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE,
    0x42, 0x60, 0x82  // IEND chunk
  ]);
  
  return pngBuffer;
}

async function testTrainingProgress() {
  try {
    console.log('🚀 开始测试训练进度功能...');
    
    // 创建测试图片
    const testImage = createTestImage();
    const testImagePath = './test-image.png';
    fs.writeFileSync(testImagePath, testImage);
    
    console.log('✅ 测试图片已创建');
    
    // 创建FormData
    const formData = new FormData();
    formData.append('images', fs.createReadStream(testImagePath));
    
    const modelId = `test-model-${Date.now()}`;
    formData.append('modelId', modelId);
    formData.append('name', '测试训练进度模型');
    formData.append('description', '用于测试训练进度更新的模型');
    formData.append('architecture', 'resnet18');
    formData.append('epochs', '10');  // 设置较少的轮次以便快速测试
    formData.append('batchSize', '16');
    
    console.log('📤 发送训练请求...');
    
    // 发送训练请求
    const response = await axios.post('http://localhost:3000/api/training', formData, {
      headers: {
        ...formData.getHeaders(),
      },
      timeout: 30000,
    });
    
    console.log('✅ 训练任务创建成功');
    console.log('📊 响应数据:', JSON.stringify(response.data, null, 2));
    
    const taskId = response.data.data.taskId;
    console.log(`📝 训练任务ID: ${taskId}`);
    
    // 定期检查训练进度
    console.log('\n🔄 开始监控训练进度...');
    
    let lastProgress = 0;
    const maxChecks = 60; // 最多检查60次（约3分钟）
    
    for (let i = 0; i < maxChecks; i++) {
      try {
        const statusResponse = await axios.get(`http://localhost:3000/api/training/${taskId}`, {
          timeout: 5000,
        });
        
        const status = statusResponse.data.data;
        const currentProgress = status.progress || 0;
        
        if (currentProgress > lastProgress) {
          console.log(`📊 训练进度: ${currentProgress}%, 当前轮次: ${status.currentEpoch || 0}/${status.epochs || 10}, 状态: ${status.status}`);
          lastProgress = currentProgress;
        }
        
        if (currentProgress >= 100) {
          console.log('✅ 训练任务完成！');
          break;
        }
        
        if (status.status === 'failed') {
          console.log('❌ 训练任务失败:', status.error);
          break;
        }
        
        if (status.status === 'cancelled') {
          console.log('⏹️ 训练任务被取消');
          break;
        }
        
        // 等待2秒后再次检查
        await new Promise(resolve => setTimeout(resolve, 2000));
        
      } catch (error) {
        console.log('⚠️ 获取训练状态失败，重试中...');
        await new Promise(resolve => setTimeout(resolve, 2000));
      }
    }
    
    // 清理测试文件
    fs.unlinkSync(testImagePath);
    console.log('🧹 测试文件已清理');
    
    // 检查模型是否保存
    console.log('\n🔍 检查模型保存情况...');
    try {
      const modelsResponse = await axios.get('http://localhost:3000/api/models');
      const models = modelsResponse.data.data || [];
      const testModel = models.find(m => m.modelId === modelId);
      
      if (testModel) {
        console.log('✅ 模型已成功保存到系统');
        console.log('📋 模型信息:', JSON.stringify(testModel, null, 2));
      } else {
        console.log('❌ 模型未找到，可能保存失败');
      }
    } catch (error) {
      console.log('❌ 获取模型列表失败:', error.message);
    }
    
  } catch (error) {
    console.error('❌ 训练进度测试失败:');
    
    if (error.response) {
      console.error('📊 服务器响应:', error.response.status, error.response.data);
    } else if (error.request) {
      console.error('🌐 网络错误:', error.message);
      console.log('💡 请确保后端服务器正在运行: npm run dev (在backend目录中)');
    } else {
      console.error('⚡ 请求配置错误:', error.message);
    }
    
    // 清理测试文件（如果存在）
    const testImagePath = './test-image.png';
    if (fs.existsSync(testImagePath)) {
      fs.unlinkSync(testImagePath);
    }
  }
}

// 运行测试
testTrainingProgress();