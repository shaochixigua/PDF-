<template>
  <div class="app">
    <h1>PDF 智能处理小工具</h1>
    
    <div class="upload-section">
      <input type="file" ref="fileInput" accept=".pdf" @change="handleFileChange" />
      <button @click="uploadFile" :disabled="!selectedFile || processing">上传 PDF</button>
    </div>
    
    <div v-if="processing" class="processing">处理中...</div>
    
    <div v-if="result" class="result-section">
      <h2>处理结果</h2>
      
      <!-- 关键词部分 -->
      <div class="section">
        <h3>关键词</h3>
        <div class="keywords">
          <div v-for="(keyword, index) in result.keywords" :key="index" class="keyword-item">
            <span class="keyword-tag">{{ getKeywordName(keyword) }}</span>
            <span class="keyword-weight">({{ getKeywordWeight(keyword) }})</span>
            <div v-if="getKeywordExplanation(keyword)" class="keyword-explanation">
              {{ getKeywordExplanation(keyword) }}
            </div>
          </div>
        </div>
      </div>
      
      <!-- 摘要部分 -->
      <div class="section">
        <h3>摘要</h3>
        <div class="summary-content">{{ result.summary }}</div>
      </div>
      
      <!-- 内容分析部分 -->
      <div class="section" v-if="result.analysis">
        <h3>内容分析</h3>
        <div class="analysis-content" v-html="formatMarkdown(result.analysis)"></div>
      </div>
      
      <!-- 高亮原文部分 -->
      <div class="section">
        <h3>高亮原文</h3>
        <div class="highlighted-text" v-html="result.highlighted_text"></div>
      </div>
      
      <!-- 操作按钮 -->
      <div class="actions">
        <button @click="exportMD">导出 MD</button>
        <button @click="generatePPT">生成 PPT</button>
      </div>
      
      <!-- PPT生成结果 -->
      <div v-if="pptResult" class="section ppt-section">
        <h3>PPT 内容</h3>
        <div class="ppt-content" v-html="formatMarkdown(pptResult.content)"></div>
        <button @click="downloadPPT">下载 PPT 文本</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      selectedFile: null,
      processing: false,
      result: null,
      pptResult: null
    };
  },
  methods: {
    handleFileChange(e) {
      this.selectedFile = e.target.files[0];
      this.pptResult = null;
    },
    async uploadFile() {
      if (!this.selectedFile) return;
      
      this.processing = true;
      const formData = new FormData();
      formData.append('file', this.selectedFile);
      
      try {
        const response = await axios.post('http://localhost:5000/api/upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        });
        this.result = response.data;
      } catch (error) {
        console.error('上传失败:', error);
        alert('上传失败，请重试');
      } finally {
        this.processing = false;
      }
    },
    
    // 获取关键词名称
    getKeywordName(keyword) {
      if (Array.isArray(keyword) && keyword.length > 0) {
        return keyword[0];
      }
      return String(keyword);
    },
    
    // 获取关键词权重
    getKeywordWeight(keyword) {
      if (Array.isArray(keyword) && keyword.length > 1) {
        const weight = parseFloat(keyword[1]);
        return isNaN(weight) ? '0.00' : weight.toFixed(2);
      }
      return '0.00';
    },
    
    // 获取关键词讲解
    getKeywordExplanation(keyword) {
      if (Array.isArray(keyword) && keyword.length > 2) {
        return keyword[2];
      }
      return '';
    },
    
    // 格式化Markdown
    formatMarkdown(text) {
      if (!text) return '';
      // 简单的Markdown转HTML
      return text
        .replace(/### (.*)/g, '<h4>$1</h4>')
        .replace(/## (.*)/g, '<h3>$1</h3>')
        .replace(/# (.*)/g, '<h2>$1</h2>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/---/g, '<hr>')
        .replace(/\n/g, '<br>');
    },
    
    exportMD() {
      if (!this.result) return;
      
      let mdContent = `# PDF 处理结果\n\n`;
      
      // 关键词
      mdContent += `## 关键词\n\n`;
      this.result.keywords.forEach(keyword => {
        const name = this.getKeywordName(keyword);
        const weight = this.getKeywordWeight(keyword);
        const explanation = this.getKeywordExplanation(keyword);
        mdContent += `- **${name}** (权重: ${weight})`;
        if (explanation) {
          mdContent += `\n  - ${explanation}`;
        }
        mdContent += '\n';
      });
      
      // 摘要
      mdContent += `\n## 摘要\n\n${this.result.summary}\n\n`;
      
      // 内容分析
      if (this.result.analysis) {
        mdContent += `## 内容分析\n\n${this.result.analysis}\n\n`;
      }
      
      // 原文
      mdContent += `## 原文\n\n${this.result.text}\n`;
      
      const blob = new Blob([mdContent], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'pdf-processed.md';
      a.click();
      URL.revokeObjectURL(url);
    },
    
    async generatePPT() {
      if (!this.result) return;
      
      this.processing = true;
      try {
        const response = await axios.post('http://localhost:5000/api/generate-ppt', {
          keywords: this.result.keywords.map(k => this.getKeywordName(k)),
          summary: this.result.summary,
          text: this.result.text,
          title: this.selectedFile ? this.selectedFile.name.replace('.pdf', '') : '文档演示'
        });
        
        if (response.data.success) {
          this.pptResult = response.data;
          alert('PPT 生成成功！');
        } else {
          alert('PPT 生成失败: ' + response.data.message);
        }
      } catch (error) {
        console.error('PPT 生成失败:', error);
        alert('PPT 生成失败，请重试');
      } finally {
        this.processing = false;
      }
    },
    
    downloadPPT() {
      if (!this.pptResult) return;
      
      const blob = new Blob([this.pptResult.content], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${this.pptResult.title || 'ppt'}.md`;
      a.click();
      URL.revokeObjectURL(url);
    }
  }
};
</script>

<style scoped>
.app {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  line-height: 1.6;
  color: #333;
}

h1 {
  text-align: center;
  color: #2c3e50;
  margin-bottom: 30px;
}

h2 {
  color: #34495e;
  border-bottom: 2px solid #3498db;
  padding-bottom: 10px;
  margin-top: 30px;
}

h3 {
  color: #2980b9;
  margin-bottom: 15px;
}

.upload-section {
  margin: 20px 0;
  padding: 30px;
  border: 2px dashed #3498db;
  border-radius: 8px;
  text-align: center;
  background-color: #f8f9fa;
}

.upload-section input[type="file"] {
  margin-bottom: 15px;
  padding: 10px;
}

.processing {
  margin: 20px 0;
  padding: 20px;
  background-color: #e3f2fd;
  border-radius: 8px;
  text-align: center;
  font-weight: bold;
  color: #1976d2;
}

.result-section {
  margin: 20px 0;
}

.section {
  margin: 25px 0;
  padding: 25px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

/* 关键词样式 */
.keywords {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.keyword-item {
  padding: 12px 15px;
  background-color: #f5f5f5;
  border-radius: 6px;
  border-left: 4px solid #3498db;
}

.keyword-tag {
  font-weight: bold;
  color: #2c3e50;
  font-size: 16px;
}

.keyword-weight {
  color: #7f8c8d;
  margin-left: 10px;
  font-size: 14px;
}

.keyword-explanation {
  margin-top: 8px;
  color: #555;
  font-size: 14px;
  line-height: 1.5;
  padding-left: 10px;
  border-left: 2px solid #bdc3c7;
}

/* 摘要样式 */
.summary-content {
  line-height: 1.8;
  text-align: justify;
  color: #444;
  font-size: 15px;
}

/* 内容分析样式 */
.analysis-content {
  line-height: 1.8;
}

.analysis-content :deep(h2) {
  color: #2980b9;
  margin-top: 20px;
  margin-bottom: 10px;
}

.analysis-content :deep(h3) {
  color: #3498db;
  margin-top: 15px;
  margin-bottom: 8px;
}

.analysis-content :deep(h4) {
  color: #5dade2;
  margin-top: 10px;
  margin-bottom: 5px;
}

.analysis-content :deep(strong) {
  color: #2c3e50;
}

.analysis-content :deep(code) {
  background-color: #f4f4f4;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'Courier New', monospace;
}

.analysis-content :deep(hr) {
  border: none;
  border-top: 1px solid #ddd;
  margin: 20px 0;
}

/* 高亮文本样式 */
.highlighted-text {
  white-space: pre-wrap;
  line-height: 1.8;
  font-size: 15px;
  color: #444;
  background-color: #fafafa;
  padding: 20px;
  border-radius: 6px;
  border: 1px solid #eee;
  max-height: 500px;
  overflow-y: auto;
}

.highlighted-text :deep(mark) {
  background-color: #ffeb3b;
  padding: 2px 4px;
  border-radius: 3px;
  font-weight: bold;
}

/* PPT部分样式 */
.ppt-section {
  background-color: #f0f7ff;
  border-color: #3498db;
}

.ppt-content {
  background-color: #fff;
  padding: 20px;
  border-radius: 6px;
  margin-bottom: 15px;
  max-height: 600px;
  overflow-y: auto;
}

.ppt-content :deep(h2) {
  color: #2980b9;
  margin-top: 20px;
}

.ppt-content :deep(h3) {
  color: #3498db;
}

.ppt-content :deep(ul) {
  margin-left: 20px;
}

.ppt-content :deep(li) {
  margin: 8px 0;
}

/* 按钮样式 */
.actions {
  margin: 25px 0;
  display: flex;
  gap: 15px;
  justify-content: center;
}

button {
  padding: 12px 30px;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 16px;
  font-weight: 500;
  transition: background-color 0.3s;
}

button:hover {
  background-color: #2980b9;
}

button:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

button:last-child {
  background-color: #27ae60;
}

button:last-child:hover {
  background-color: #229954;
}

.ppt-section button {
  background-color: #9b59b6;
}

.ppt-section button:hover {
  background-color: #8e44ad;
}
</style>
